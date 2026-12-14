"""Data models used by the comparison engine."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class FieldChange:
    old: Any
    new: Any


@dataclass
class ComparisonResult:
    keys: list[str]
    added: list[dict[str, Any]] = field(default_factory=list)
    removed: list[dict[str, Any]] = field(default_factory=list)
    modified: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "keys": self.keys,
            "summary": {
                "added": len(self.added),
                "removed": len(self.removed),
                "modified": len(self.modified),
            },
            "added": self.added,
            "removed": self.removed,
            "modified": self.modified,
        }

    def to_jsonable(self) -> dict[str, Any]:
        return asdict(self)
