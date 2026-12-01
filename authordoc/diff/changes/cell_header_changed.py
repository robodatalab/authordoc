from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc import cells
from authordoc import storydoc
from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellHeaderChanged(author_doc_change.AuthorDocChange):
    header_before: cells.Cell
    header_after: cells.Cell

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_header_changed(self)

    def invert(self) -> CellHeaderChanged:
        inverted = CellHeaderChanged(self.header_after, self.header_before)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_after = [
            self.header_after.with_source(cell.source) if cell.unique_id == self.header_after.unique_id else cell
            for cell in doc.cells
        ]
        applied = storydoc.Document.from_cells(cells_after, doc.path, doc.suggestions)
        return applied
