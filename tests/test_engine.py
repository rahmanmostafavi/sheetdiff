import pytest

from sheetdiff.engine import ComparisonError, compare_records


def test_detects_added_removed_and_modified_rows():
    old = [{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]
    new = [{"id": 2, "name": "Bee"}, {"id": 3, "name": "C"}]
    result = compare_records(old, new, ["id"])
    assert result.to_dict()["summary"] == {"added": 1, "removed": 1, "modified": 1}
    assert result.modified[0]["changes"]["name"] == {"old": "B", "new": "Bee"}


def test_row_order_does_not_affect_matching():
    old = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]
    new = [{"id": 2, "v": "b"}, {"id": 1, "v": "a"}]
    result = compare_records(old, new, ["id"])
    assert result.to_dict()["summary"] == {"added": 0, "removed": 0, "modified": 0}


def test_supports_composite_keys():
    old = [{"id": 1, "region": "N", "v": 1}]
    new = [{"id": 1, "region": "S", "v": 1}]
    result = compare_records(old, new, ["id", "region"])
    assert len(result.added) == 1
    assert len(result.removed) == 1


def test_rejects_duplicate_keys():
    rows = [{"id": 1}, {"id": 1}]
    with pytest.raises(ComparisonError, match="duplicate"):
        compare_records(rows, [], ["id"])


def test_rejects_empty_keys():
    with pytest.raises(ComparisonError, match="empty key"):
        compare_records([{"id": ""}], [], ["id"])


def test_rejects_missing_key_column():
    with pytest.raises(ComparisonError, match="missing key"):
        compare_records([{"name": "A"}], [], ["id"])
