from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.storydoc import Document

if TYPE_CHECKING:
    from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor
    from authordoc.cells.cell import Cell

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellHeaderChanged(AuthorDocChange):
    header_before: Cell
    header_after: Cell

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_header_changed(self)

    def invert(self) -> CellHeaderChanged:
        inverted = CellHeaderChanged(self.header_after, self.header_before)
        return inverted

    def apply(self, doc: Document) -> Document:
        cells = [
            self.header_after.with_source(cell.source) if cell.unique_id == self.header_after.unique_id else cell
            for cell in doc.cells
        ]
        applied = Document.from_cells(cells, doc.path, doc.suggestions)
        return applied
