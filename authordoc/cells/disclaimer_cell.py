from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TypeVar
from uuid import uuid4

from authordoc import cells
from authordoc.cells import cell


DISCLAIMER = "disclaimer"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class DisclaimerCell(cell.Cell):
    kind: str = field(default=DISCLAIMER, init=False)
    title: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> DisclaimerCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> DisclaimerCell:
        return replace(self, folded=folded)

    def accept(self, visitor: cells.CellVisitor[_Result]) -> _Result:
        return visitor.visit_disclaimer(self)
