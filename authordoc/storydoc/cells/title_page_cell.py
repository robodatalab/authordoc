from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TypeVar
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_visitor


TITLE_PAGE = "title-page"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class TitlePageCell(cell.Cell):
    kind: str = field(default=TITLE_PAGE, init=False)
    title: str = ""
    subtitle: str = ""
    author: str = ""
    publisher: str = ""
    date: str = ""
    version: str = ""
    isbn: str = ""
    cover_designer: str = ""
    language: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> TitlePageCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> TitlePageCell:
        return replace(self, folded=folded)

    def accept(self, visitor: cell_visitor.CellVisitor[_Result]) -> _Result:
        return visitor.visit_title_page(self)
