"""Minimal desktop entry point; full comparison workflow is on the roadmap."""

import sys


def main() -> None:
    try:
        from PySide6.QtWidgets import QApplication, QLabel, QMainWindow
    except ImportError as exc:
        raise SystemExit(
            "Desktop dependencies are missing. Install them with: uv sync --extra desktop"
        ) from exc

    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("SheetDiff")
    window.resize(760, 420)
    label = QLabel(
        "SheetDiff\n\nDesktop workflow is under development.\n"
        "Use the CLI today: sheetdiff compare OLD NEW --key COLUMN"
    )
    label.setMargin(24)
    window.setCentralWidget(label)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
