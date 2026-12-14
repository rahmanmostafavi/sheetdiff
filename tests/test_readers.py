import csv

import pytest
from openpyxl import Workbook

from sheetdiff.readers import InputFileError, read_table


def test_reads_csv_with_utf8_bom(tmp_path):
    path = tmp_path / "sample.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id", "name"])
        writer.writeheader()
        writer.writerow({"id": "1", "name": "Metro"})
    assert read_table(path) == [{"id": "1", "name": "Metro"}]


def test_rejects_csv_rows_with_extra_columns(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("id,name\n1,Metro,extra\n", encoding="utf-8")
    with pytest.raises(InputFileError, match="values"):
        read_table(path)


def test_reads_selected_xlsx_worksheet(tmp_path):
    path = tmp_path / "sample.xlsx"
    workbook = Workbook()
    workbook.active.title = "Data"
    workbook.active.append(["id", "name"])
    workbook.active.append([1, "Metro"])
    workbook.create_sheet("Other").append(["ignored"])
    workbook.save(path)
    assert read_table(path, "Data") == [{"id": 1, "name": "Metro"}]


def test_rejects_unknown_worksheet(tmp_path):
    path = tmp_path / "sample.xlsx"
    workbook = Workbook()
    workbook.save(path)
    with pytest.raises(InputFileError, match="not found"):
        read_table(path, "Missing")
