from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


PART = "part"


@dataclass(frozen=True)
class PartCell(cell.Cell):
    kind: str = field(default=PART, init=False)
    title: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> PartCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> PartCell:
        return replace(self, folded=folded)
