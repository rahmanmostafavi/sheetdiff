"""Readers for CSV and Excel workbooks."""

import csv
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


class InputFileError(ValueError):
    """Raised when an input file cannot be read as a supported table."""


def read_table(path: str | Path, sheet: str | None = None) -> list[dict[str, Any]]:
    file_path = Path(path)
    if not file_path.is_file():
        raise InputFileError(f"File does not exist: {file_path}")

    suffix = file_path.suffix.lower()
    try:
        if suffix == ".csv":
            return _read_csv(file_path)
        if suffix == ".xlsx":
            return _read_xlsx(file_path, sheet)
    except (OSError, UnicodeError, csv.Error, KeyError) as exc:
        raise InputFileError(f"Could not read {file_path}: {exc}") from exc

    raise InputFileError(f"Unsupported file type: {suffix}. Use .csv or .xlsx.")


def _validate_headers(values: tuple[Any, ...] | list[Any], file_type: str) -> list[str]:
    headers = [str(value).strip() if value is not None else "" for value in values]
    if not headers or any(not name for name in headers) or len(set(headers)) != len(headers):
        raise InputFileError(f"{file_type} headers must be non-empty and unique.")
    return headers


def _read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        headers_row = next(reader, None)
        if headers_row is None:
            raise InputFileError(f"CSV has no header row: {path}")
        headers = _validate_headers(headers_row, "CSV")
        records = []
        for line_number, values in enumerate(reader, start=2):
            if not values or all(value == "" for value in values):
                continue
            if len(values) > len(headers):
                raise InputFileError(
                    f"CSV row {line_number} has {len(values)} values for {len(headers)} columns."
                )
            records.append({
                header: values[index] if index < len(values) else ""
                for index, header in enumerate(headers)
            })
        return records


def _read_xlsx(path: Path, sheet: str | None) -> list[dict[str, Any]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if sheet is None:
            worksheet = workbook.active
        elif sheet in workbook.sheetnames:
            worksheet = workbook[sheet]
        else:
            raise InputFileError(
                f"Worksheet '{sheet}' not found. Available: {', '.join(workbook.sheetnames)}"
            )

        rows = worksheet.iter_rows(values_only=True)
        headers_row = next(rows, None)
        if not headers_row:
            return []
        headers = _validate_headers(headers_row, "Excel")

        records = []
        for values in rows:
            if all(value is None for value in values):
                continue
            records.append({
                headers[index]: values[index] if index < len(values) else None
                for index in range(len(headers))
            })
        return records
    finally:
        workbook.close()
