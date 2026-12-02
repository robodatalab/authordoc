from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_removed
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellAdded(author_doc_change.AuthorDocChange):
    cell_index: int
    cell: cell.Cell

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_added(self)

    def invert(self) -> cell_removed.CellRemoved:
        inverse = cell_removed.CellRemoved(self.cell_index, self.cell)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_before = doc.cells
        leading_cells = cells_before[: self.cell_index]
        trailing_cells = cells_before[self.cell_index :]
        cells_after = [*leading_cells, self.cell, *trailing_cells]
        updated_document = storydoc.Document.from_cells(cells_after, doc.path)
        return updated_document
