"""HTML and Excel report exporters."""

import html
import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from sheetdiff.models import ComparisonResult
import json
from pathlib import Path
from typing import Any
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sheetdiff.models import ComparisonResult


def _display(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)


def export_html(result: ComparisonResult, path: str | Path) -> None:
    """Write a self-contained HTML comparison report."""
    summary = result.to_dict()["summary"]

    def table(headers: list[str], rows: list[list[Any]]) -> str:
        head = "".join(f"<th>{html.escape(label)}</th>" for label in headers)
        body = "".join("<tr>" + "".join(
            f"<td>{html.escape(_display(value))}</td>" for value in row
        ) + "</tr>" for row in rows)
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"

    sections = [
        ("Added records", table(["Record"], [[row] for row in result.added])),
        ("Removed records", table(["Record"], [[row] for row in result.removed])),
        ("Modified fields", table(
            ["Key", "Column", "Old value", "New value"],
            [[item["key"], col, values["old"], values["new"]]
             for item in result.modified for col, values in item["changes"].items()],
        )),
    ]
    content = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SheetDiff comparison report</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:32px;color:#202124}}
.summary{{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0}}
.metric{{padding:14px 18px;background:#f1f3f4;border-radius:8px;min-width:110px}}
.metric strong{{display:block;font-size:24px}} section{{margin:28px 0}}
table{{border-collapse:collapse;width:100%;margin-top:12px}}
th,td{{border:1px solid #dadce0;padding:9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
th{{background:#f1f3f4}} tr:nth-child(even){{background:#fafafa}}
</style></head><body>
<h1>SheetDiff comparison report</h1>
<p>Key columns: {html.escape(", ".join(result.keys))}</p>
<div class="summary">
<div class="metric">Added<strong>{summary["added"]}</strong></div>
<div class="metric">Removed<strong>{summary["removed"]}</strong></div>
<div class="metric">Modified<strong>{summary["modified"]}</strong></div>
</div>
{''.join(f"<section><h2>{title}</h2>{body}</section>" for title, body in sections)}
</body></html>"""
    Path(path).write_text(content, encoding="utf-8")


def export_xlsx(result: ComparisonResult, path: str | Path) -> None:
    """Write a formatted workbook with summary and change details."""
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary.append(["SheetDiff comparison report"])
    summary.append(["Key columns", ", ".join(result.keys)])
    summary.append([])
    summary.append(["Change type", "Record count"])
    summary.append(["Added", len(result.added)])
    summary.append(["Removed", len(result.removed)])
    summary.append(["Modified records", len(result.modified)])
    summary.append(["Modified fields", sum(len(item["changes"]) for item in result.modified)])
    for cell in summary[1]:
        cell.font = Font(bold=True, size=16, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="244062")
    for cell in summary[4]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="4472C4")
    summary.column_dimensions["A"].width = 24
    summary.column_dimensions["B"].width = 48

    def add_records(title: str, records: list[dict[str, Any]]) -> None:
        sheet = workbook.create_sheet(title)
        headers = list(dict.fromkeys(k for row in records for k in row)) or result.keys
        sheet.append(headers)
        for record in records:
            sheet.append([_display(record.get(key)) for key in headers])
        _format_sheet(sheet)

    add_records("Added", result.added)
    add_records("Removed", result.removed)
    modified = workbook.create_sheet("Modified")
    modified.append(["Key", "Column", "Old value", "New value"])
    for item in result.modified:
        for column, values in item["changes"].items():
            modified.append([_display(item["key"]), column,
                             _display(values["old"]), _display(values["new"])])
    _format_sheet(modified)
    workbook.save(path)


def _format_sheet(sheet: Any) -> None:
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="4472C4")
        cell.alignment = Alignment(wrap_text=True)
    for cells in sheet.columns:
        letter = get_column_letter(cells[0].column)
        width = min(max(max(len(_display(cell.value)) for cell in cells) + 2, 12), 48)
        sheet.column_dimensions[letter].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
