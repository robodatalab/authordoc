from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TypeVar
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_visitor


BLURB = "blurb"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class BlurbCell(cell.Cell):
    kind: str = field(default=BLURB, init=False)
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> BlurbCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> BlurbCell:
        return replace(self, folded=folded)

    def accept(self, visitor: cell_visitor.CellVisitor[_Result]) -> _Result:
        return visitor.visit_blurb(self)
