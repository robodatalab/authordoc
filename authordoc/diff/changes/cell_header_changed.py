from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellHeaderChanged(author_doc_change.AuthorDocChange):
    header_before: cell.Cell
    header_after: cell.Cell

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_header_changed(self)

    def invert(self) -> CellHeaderChanged:
        inverted = CellHeaderChanged(self.header_after, self.header_before)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_after = [
            self.header_after.with_source(c.source) if c.unique_id == self.header_after.unique_id else c
            for c in doc.cells
        ]
        applied = storydoc.Document.from_cells(cells_after, doc.path, doc.suggestions)
        return applied
