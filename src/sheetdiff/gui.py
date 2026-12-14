"""Desktop interface for comparing CSV and XLSX files."""

import json
import sys
from pathlib import Path
from typing import Any

from sheetdiff.engine import ComparisonError, compare_records
from sheetdiff.readers import InputFileError, read_table


def main() -> None:
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import (
            QApplication,
            QFileDialog,
            QFormLayout,
            QHBoxLayout,
            QLabel,
            QLineEdit,
            QMainWindow,
            QMessageBox,
            QPushButton,
            QTableWidget,
            QTableWidgetItem,
            QVBoxLayout,
            QWidget,
        )
    except ImportError as exc:
        raise SystemExit(
            "Desktop dependencies are missing. Install them with: uv sync --extra desktop"
        ) from exc

    class SheetDiffWindow(QMainWindow):
        def __init__(self) -> None:
            super().__init__()
            self.setWindowTitle("SheetDiff")
            self.resize(980, 640)

            self.old_path = QLineEdit()
            self.new_path = QLineEdit()
            self.keys = QLineEdit()
            self.keys.setPlaceholderText("e.g. id or id,region")
            self.sheet = QLineEdit()
            self.sheet.setPlaceholderText("Optional worksheet name (XLSX)")
            self.summary = QLabel("Select two files and enter at least one key column.")
            self.table = QTableWidget(0, 5)
            self.table.setHorizontalHeaderLabels(
                ["Change", "Key", "Column", "Old value", "New value"]
            )
            self.table.horizontalHeader().setStretchLastSection(True)
            self.table.setAlternatingRowColors(True)
            self.last_report: dict[str, Any] | None = None

            central = QWidget()
            layout = QVBoxLayout(central)
            form = QFormLayout()
            form.addRow("Old file", self._file_row(self.old_path))
            form.addRow("New file", self._file_row(self.new_path))
            form.addRow("Key columns", self.keys)
            form.addRow("Worksheet", self.sheet)
            layout.addLayout(form)

            actions = QHBoxLayout()
            compare_button = QPushButton("Compare")
            compare_button.clicked.connect(self.compare)
            export_json_button = QPushButton("Export JSON")
            export_json_button.clicked.connect(lambda: self.export_report("json"))
            export_html_button = QPushButton("Export HTML")
            export_html_button.clicked.connect(lambda: self.export_report("html"))
            export_excel_button = QPushButton("Export Excel")
            export_excel_button.clicked.connect(lambda: self.export_report("xlsx"))
            actions.addWidget(compare_button)
            actions.addWidget(export_json_button)
            actions.addWidget(export_html_button)
            actions.addWidget(export_excel_button)
            actions.addStretch()
            layout.addLayout(actions)
            layout.addWidget(self.summary)
            layout.addWidget(self.table)
            self.setCentralWidget(central)

        @staticmethod
        def _file_row(target: QLineEdit) -> QWidget:
            row = QWidget()
            layout = QHBoxLayout(row)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(target)
            button = QPushButton("Browse…")
            button.clicked.connect(lambda: SheetDiffWindow._browse(target))
            layout.addWidget(button)
            return row

        @staticmethod
        def _browse(target: QLineEdit) -> None:
            path, _ = QFileDialog.getOpenFileName(
                None, "Select a table", "", "Tables (*.csv *.xlsx)"
            )
            if path:
                target.setText(path)

        def compare(self) -> None:
            key_columns = [part.strip() for part in self.keys.text().split(",") if part.strip()]
            if not key_columns:
                QMessageBox.warning(self, "Missing key", "Enter at least one key column.")
                return
            try:
                old_rows = read_table(self.old_path.text(), self.sheet.text() or None)
                new_rows = read_table(self.new_path.text(), self.sheet.text() or None)
                result = compare_records(old_rows, new_rows, key_columns)
            except (InputFileError, ComparisonError, OSError) as exc:
                QMessageBox.critical(self, "Comparison failed", str(exc))
                return

            report = result.to_dict()
            self.last_report = report
            counts = report["summary"]
            self.summary.setText(
                f"Added: {counts['added']}    Removed: {counts['removed']}    "
                f"Modified: {counts['modified']}"
            )
            display_rows: list[tuple[str, str, str, str, str]] = []
            for item in result.added:
                display_rows.append(("Added", self._key_text(item, key_columns), "", "", self._json(item)))
            for item in result.removed:
                display_rows.append(("Removed", self._key_text(item, key_columns), "", self._json(item), ""))
            for item in result.modified:
                key_text = self._json(item["key"])
                for column, values in item["changes"].items():
                    display_rows.append(
                        ("Modified", key_text, column, self._json(values["old"]), self._json(values["new"]))
                    )

            self.table.setRowCount(len(display_rows))
            for row_index, values in enumerate(display_rows):
                for column_index, value in enumerate(values):
                    cell = QTableWidgetItem(value)
                    cell.setFlags(cell.flags() ^ Qt.ItemFlag.ItemIsEditable)
                    self.table.setItem(row_index, column_index, cell)
            self.table.resizeColumnsToContents()

        @staticmethod
        def _key_text(record: dict[str, Any], keys: list[str]) -> str:
            return SheetDiffWindow._json({key: record.get(key) for key in keys})

        @staticmethod
        def _json(value: Any) -> str:
            return json.dumps(value, ensure_ascii=False, default=str)

        def export_report(self, report_format: str) -> None:
            if self.last_report is None:
                QMessageBox.information(self, "No report", "Run a comparison first.")
                return
            choices = {
                "json": ("JSON files (*.json)", "sheetdiff-report.json"),
                "html": ("HTML files (*.html)", "sheetdiff-report.html"),
                "xlsx": ("Excel files (*.xlsx)", "sheetdiff-report.xlsx"),
            }
            file_filter, default_name = choices[report_format]
            path, _ = QFileDialog.getSaveFileName(self, "Save report", default_name, file_filter)
            if not path:
                return
            try:
                if report_format == "json":
                    Path(path).write_text(
                        json.dumps(self.last_report, ensure_ascii=False, indent=2, default=str) + "\\n",
                        encoding="utf-8",
                    )
                else:
                    from sheetdiff.models import ComparisonResult
                    from sheetdiff.reports import export_html, export_xlsx
                    result = ComparisonResult(
                        keys=self.last_report["keys"],
                        added=self.last_report["added"],
                        removed=self.last_report["removed"],
                        modified=self.last_report["modified"],
                    )
                    if report_format == "html":
                        export_html(result, path)
                    else:
                        export_xlsx(result, path)
            except (OSError, ValueError) as exc:
                QMessageBox.critical(self, "Export failed", str(exc))
                return
            QMessageBox.information(self, "Export complete", f"Report saved to {path}")

    app = QApplication(sys.argv)
    window = SheetDiffWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
