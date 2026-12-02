from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELL_SUGGESTION_CHANGED = "suggestion"

_SUGGESTION_BEFORE = "before"
_SUGGESTION_AFTER = "after"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellSuggestionChanged(author_doc_change.AuthorDocChange):
    cell_id: str
    suggestion_before: suggestion.Suggestion | None
    suggestion_after: suggestion.Suggestion | None

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_suggestion_changed(self)

    def invert(self) -> CellSuggestionChanged:
        inverse = CellSuggestionChanged(self.cell_id, self.suggestion_after, self.suggestion_before)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        suggestion_after = self.suggestion_after
        if suggestion_after is None:
            updated_document = doc.without_suggestion(self.cell_id)
            return updated_document
        updated_document = doc.clone()
        updated_document.set_suggestion(suggestion_after)
        return updated_document

    def serialize(self) -> str:
        attributes: dict[str, str] = {}
        if self.suggestion_before is not None:
            serialized_before = self.suggestion_before.serialize()
            attributes[_SUGGESTION_BEFORE] = serialized_before
        if self.suggestion_after is not None:
            serialized_after = self.suggestion_after.serialize()
            attributes[_SUGGESTION_AFTER] = serialized_after
        change_marker = suggestion.ChangeMarker(CELL_SUGGESTION_CHANGED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellSuggestionChanged:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        suggestion_before: suggestion.Suggestion | None = None
        if _SUGGESTION_BEFORE in attributes:
            serialized_before = attributes[_SUGGESTION_BEFORE]
            suggestion_before = suggestion.Suggestion.deserialize(serialized_before)
        suggestion_after: suggestion.Suggestion | None = None
        if _SUGGESTION_AFTER in attributes:
            serialized_after = attributes[_SUGGESTION_AFTER]
            suggestion_after = suggestion.Suggestion.deserialize(serialized_after)
        change = cls(cell_id, suggestion_before, suggestion_after)
        return change
