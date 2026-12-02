from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


DIVIDER = "divider"


@dataclass(frozen=True)
class DividerCell(cell.Cell):
    kind: str = field(default=DIVIDER, init=False)
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> DividerCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> DividerCell:
        return replace(self, folded=folded)
