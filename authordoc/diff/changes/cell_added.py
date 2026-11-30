from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.diff.changes import cell_removed
from authordoc.storydoc import Document

if TYPE_CHECKING:
    from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor
    from authordoc.cells.cell import Cell
    from authordoc.suggestion import Suggestion

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellAdded(AuthorDocChange):
    cell_index: int
    cell: Cell
    suggestion: Suggestion | None = None

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_added(self)

    def invert(self) -> cell_removed.CellRemoved:
        inverted = cell_removed.CellRemoved(self.cell_index, self.cell, self.suggestion)
        return inverted

    def apply(self, doc: Document) -> Document:
        cells_before = doc.cells
        cells_above = cells_before[: self.cell_index]
        cells_below = cells_before[self.cell_index :]
        cells = [*cells_above, self.cell, *cells_below]
        suggestions = doc.suggestions
        if self.suggestion is not None:
            suggestions.append(self.suggestion)
        applied = Document.from_cells(cells, doc.path, suggestions)
        return applied
