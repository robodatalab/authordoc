from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_added
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellRemoved(author_doc_change.AuthorDocChange):
    cell_index: int
    cell: cell.Cell
    suggestion: suggestion.Suggestion | None = None

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_removed(self)

    def invert(self) -> cell_added.CellAdded:
        inverted = cell_added.CellAdded(self.cell_index, self.cell, self.suggestion)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_before = doc.cells
        cells_above = cells_before[: self.cell_index]
        cells_below = cells_before[self.cell_index + 1 :]
        cells_after = [*cells_above, *cells_below]
        cell_ids_kept = {c.unique_id for c in cells_after}
        suggestions_of_the_cells_kept = [
            suggestion for suggestion in doc.suggestions if suggestion.cell_id in cell_ids_kept
        ]
        applied = storydoc.Document.from_cells(cells_after, doc.path, suggestions_of_the_cells_kept)
        return applied
