"""Key-based comparison logic."""

from collections.abc import Iterable
from typing import Any

from sheetdiff.models import ComparisonResult


class ComparisonError(ValueError):
    """Raised when records cannot be compared safely."""


def _index_records(
    records: Iterable[dict[str, Any]], keys: list[str], label: str
) -> dict[tuple[Any, ...], dict[str, Any]]:
    indexed: dict[tuple[Any, ...], dict[str, Any]] = {}
    for row_number, record in enumerate(records, start=2):
        missing = [key for key in keys if key not in record]
        if missing:
            raise ComparisonError(f"{label} row {row_number} is missing key column(s): {missing}")
        key_value = tuple(record[key] for key in keys)
        if any(value is None or value == "" for value in key_value):
            raise ComparisonError(f"{label} row {row_number} has an empty key: {key_value}")
        try:
            hash(key_value)
        except TypeError as exc:
            raise ComparisonError(f"{label} row {row_number} has an unhashable key.") from exc
        if key_value in indexed:
            raise ComparisonError(f"{label} contains duplicate key at row {row_number}: {key_value}")
        indexed[key_value] = record
    return indexed


def compare_records(
    old_records: list[dict[str, Any]],
    new_records: list[dict[str, Any]],
    keys: list[str],
) -> ComparisonResult:
    if not keys or any(not key.strip() for key in keys):
        raise ComparisonError("At least one non-empty key column is required.")
    if len(set(keys)) != len(keys):
        raise ComparisonError("Key columns must be unique.")

    old_index = _index_records(old_records, keys, "Old file")
    new_index = _index_records(new_records, keys, "New file")
    result = ComparisonResult(keys=keys)

    for key in new_index.keys() - old_index.keys():
        result.added.append(new_index[key])
    for key in old_index.keys() - new_index.keys():
        result.removed.append(old_index[key])

    for key in old_index.keys() & new_index.keys():
        before, after = old_index[key], new_index[key]
        changes = {
            column: {"old": before.get(column), "new": after.get(column)}
            for column in before.keys() | after.keys()
            if before.get(column) != after.get(column)
        }
        if changes:
            result.modified.append({"key": dict(zip(keys, key)), "changes": changes})

    result.added.sort(key=lambda row: tuple(str(row.get(k)) for k in keys))
    result.removed.sort(key=lambda row: tuple(str(row.get(k)) for k in keys))
    result.modified.sort(key=lambda item: tuple(str(item["key"].get(k)) for k in keys))
    return result
