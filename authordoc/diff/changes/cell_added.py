from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_removed
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellAdded(author_doc_change.AuthorDocChange):
    cell_index: int
    cell: cell.Cell
    suggestion: suggestion.Suggestion | None = None

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_added(self)

    def invert(self) -> cell_removed.CellRemoved:
        inverted = cell_removed.CellRemoved(self.cell_index, self.cell, self.suggestion)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_before = doc.cells
        cells_above = cells_before[: self.cell_index]
        cells_below = cells_before[self.cell_index :]
        cells_after = [*cells_above, self.cell, *cells_below]
        suggestions = doc.suggestions
        if self.suggestion is not None:
            suggestions.append(self.suggestion)
        applied = storydoc.Document.from_cells(cells_after, doc.path, suggestions)
        return applied
