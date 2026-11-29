from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.author_doc_change import AuthorDocChange

if TYPE_CHECKING:
    from authordoc.author_doc_change_visitor import AuthorDocChangeVisitor
    from authordoc.cells.cell import Cell
    from authordoc.suggestion import Suggestion

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellSuggestionChanged(AuthorDocChange):
    cell_id: str
    suggestion_before: Suggestion | None
    suggestion_after: Suggestion | None

    def accept(self, visitor: AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_suggestion_changed(self)

    def invert(self) -> CellSuggestionChanged:
        inverted = CellSuggestionChanged(self.cell_id, self.suggestion_after, self.suggestion_before)
        return inverted

    def apply_to_cells(self, cells: Sequence[Cell]) -> list[Cell]:
        return list(cells)

    def apply_to_suggestions(self, suggestions: Sequence[Suggestion]) -> list[Suggestion]:
        other_suggestions = [suggestion for suggestion in suggestions if suggestion.cell_id != self.cell_id]
        suggestion_after = self.suggestion_after
        if suggestion_after is None:
            return other_suggestions
        the_cell_had_a_suggestion = any(suggestion.cell_id == self.cell_id for suggestion in suggestions)
        if not the_cell_had_a_suggestion:
            return [*other_suggestions, suggestion_after]
        changed = [suggestion_after if suggestion.cell_id == self.cell_id else suggestion for suggestion in suggestions]
        return changed
