from openpyxl import load_workbook

from sheetdiff.engine import compare_records
from sheetdiff.reports import export_html, export_xlsx
from sheetdiff.reports import export_html, export_xlsx


def sample_result():
    return compare_records(
        [{"id": 1, "name": "Old <name>"}, {"id": 2, "name": "Removed"}],
        [{"id": 1, "name": "New & name"}, {"id": 3, "name": "Added"}],
        ["id"],
    )


def test_exports_html_with_escaped_values(tmp_path):
    path = tmp_path / "report.html"
    export_html(sample_result(), path)
    content = path.read_text(encoding="utf-8")
    assert "Added records" in content
    assert "Old &lt;name&gt;" in content
    assert "New &amp; name" in content


def test_exports_xlsx_with_summary_and_details(tmp_path):
    path = tmp_path / "report.xlsx"
    export_xlsx(sample_result(), path)
    workbook = load_workbook(path, data_only=True)
    assert workbook.sheetnames == ["Summary", "Added", "Removed", "Modified"]
    assert workbook["Summary"]["B5"].value == 1
    assert workbook["Summary"]["B6"].value == 1
    assert workbook["Summary"]["B7"].value == 1
    assert workbook["Modified"]["B2"].value == "name"
    assert workbook["Modified"]["C2"].value == "Old <name>"
    assert workbook["Modified"]["D2"].value == "New & name"
    workbook.close()
