import csv

from sheetdiff.readers import read_table


def test_reads_csv_with_utf8_bom(tmp_path):
    path = tmp_path / "sample.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id", "name"])
        writer.writeheader()
        writer.writerow({"id": "1", "name": "Metro"})
    assert read_table(path) == [{"id": "1", "name": "Metro"}]
