from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellSuggestionChanged(author_doc_change.AuthorDocChange):
    cell_id: str
    suggestion_before: suggestion.Suggestion | None
    suggestion_after: suggestion.Suggestion | None

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_suggestion_changed(self)

    def invert(self) -> CellSuggestionChanged:
        inverted = CellSuggestionChanged(self.cell_id, self.suggestion_after, self.suggestion_before)
        return inverted

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        suggestion_after = self.suggestion_after
        if suggestion_after is None:
            without_the_suggestion = doc.without_suggestion(self.cell_id)
            return without_the_suggestion
        with_the_suggestion = doc.with_suggestion(suggestion_after)
        return with_the_suggestion
