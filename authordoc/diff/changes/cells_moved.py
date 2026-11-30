from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.storydoc import Document

if TYPE_CHECKING:
    from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellsMoved(AuthorDocChange):
    cell_ids_before: list[str]
    cell_ids_after: list[str]

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cells_moved(self)

    def invert(self) -> CellsMoved:
        inverted = CellsMoved(self.cell_ids_after, self.cell_ids_before)
        return inverted

    def apply(self, doc: Document) -> Document:
        cell_of_id = {cell.unique_id: cell for cell in doc.cells}
        cells = [cell_of_id[cell_id] for cell_id in self.cell_ids_after]
        applied = Document.from_cells(cells, doc.path, doc.suggestions)
        return applied
