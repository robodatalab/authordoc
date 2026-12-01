from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TypeVar
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_visitor


CHAPTER = "chapter"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class ChapterCell(cell.Cell):
    kind: str = field(default=CHAPTER, init=False)
    title: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> ChapterCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> ChapterCell:
        return replace(self, folded=folded)

    def accept(self, visitor: cell_visitor.CellVisitor[_Result]) -> _Result:
        return visitor.visit_chapter(self)
