from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeVar

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.storydoc import Document

if TYPE_CHECKING:
    from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor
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

    def apply(self, doc: Document) -> Document:
        suggestion_after = self.suggestion_after
        if suggestion_after is None:
            without_the_suggestion = doc.without_suggestion(self.cell_id)
            return without_the_suggestion
        with_the_suggestion = doc.with_suggestion(suggestion_after)
        return with_the_suggestion
