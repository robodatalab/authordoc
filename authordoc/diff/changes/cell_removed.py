from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.diff.changes import cell_added
from authordoc.storydoc import Document

if TYPE_CHECKING:
    from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor
    from authordoc.cells.cell import Cell
    from authordoc.suggestion import Suggestion

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellRemoved(AuthorDocChange):
    cell_index: int
    cell: Cell
    suggestion: Suggestion | None = None

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_removed(self)

    def invert(self) -> cell_added.CellAdded:
        inverted = cell_added.CellAdded(self.cell_index, self.cell, self.suggestion)
        return inverted

    def apply(self, doc: Document) -> Document:
        cells_before = doc.cells
        cells_above = cells_before[: self.cell_index]
        cells_below = cells_before[self.cell_index + 1 :]
        cells = [*cells_above, *cells_below]
        cell_ids_kept = {cell.unique_id for cell in cells}
        suggestions_of_the_cells_kept = [
            suggestion for suggestion in doc.suggestions if suggestion.cell_id in cell_ids_kept
        ]
        applied = Document.from_cells(cells, doc.path, suggestions_of_the_cells_kept)
        return applied
