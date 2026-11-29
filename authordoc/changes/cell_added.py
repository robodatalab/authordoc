from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.author_doc_change import AuthorDocChange
from authordoc.changes import cell_removed

if TYPE_CHECKING:
    from authordoc.author_doc_change_visitor import AuthorDocChangeVisitor
    from authordoc.cells.cell import Cell
    from authordoc.suggestion import Suggestion

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellAdded(AuthorDocChange):
    cell_index: int
    cell: Cell

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_added(self)

    def invert(self) -> cell_removed.CellRemoved:
        inverted = cell_removed.CellRemoved(self.cell_index, self.cell)
        return inverted

    def apply_to_cells(self, cells: Sequence[Cell]) -> list[Cell]:
        cells_above = cells[: self.cell_index]
        cells_below = cells[self.cell_index :]
        return [*cells_above, self.cell, *cells_below]

    def apply_to_suggestions(self, suggestions: Sequence[Suggestion]) -> list[Suggestion]:
        return list(suggestions)
