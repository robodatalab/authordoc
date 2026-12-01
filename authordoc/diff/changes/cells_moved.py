from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellsMoved(author_doc_change.AuthorDocChange):
    cell_ids_before: list[str]
    cell_ids_after: list[str]

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cells_moved(self)

    def invert(self) -> CellsMoved:
        inverted = CellsMoved(self.cell_ids_after, self.cell_ids_before)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cell_of_id = {cell.unique_id: cell for cell in doc.cells}
        cells = [cell_of_id[cell_id] for cell_id in self.cell_ids_after]
        applied = storydoc.Document.from_cells(cells, doc.path, doc.suggestions)
        return applied
