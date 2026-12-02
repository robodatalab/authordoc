from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELL_TEXT_CHANGED = "text"

_FROM = "from"
_TEXT_REMOVED = "removed"
_TEXT_WRITTEN = "written"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellTextChanged(author_doc_change.AuthorDocChange):
    cell_id: str
    from_character: int
    text_removed: str
    text_written: str

    @classmethod
    def between(cls, cell_id: str, text_before: str, text_after: str) -> CellTextChanged:
        characters_same_at_the_start = 0
        while (
            characters_same_at_the_start < len(text_before)
            and characters_same_at_the_start < len(text_after)
            and text_before[characters_same_at_the_start] == text_after[characters_same_at_the_start]
        ):
            characters_same_at_the_start += 1
        characters_same_at_the_end = 0
        while (
            characters_same_at_the_end < len(text_before) - characters_same_at_the_start
            and characters_same_at_the_end < len(text_after) - characters_same_at_the_start
            and text_before[len(text_before) - 1 - characters_same_at_the_end]
            == text_after[len(text_after) - 1 - characters_same_at_the_end]
        ):
            characters_same_at_the_end += 1
        text_removed = text_before[characters_same_at_the_start : len(text_before) - characters_same_at_the_end]
        text_written = text_after[characters_same_at_the_start : len(text_after) - characters_same_at_the_end]
        changed = cls(cell_id, characters_same_at_the_start, text_removed, text_written)
        return changed

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_text_changed(self)

    def invert(self) -> CellTextChanged:
        inverted = CellTextChanged(self.cell_id, self.from_character, self.text_written, self.text_removed)
        return inverted

    def text_after(self, text_before: str) -> str:
        text_ahead = text_before[: self.from_character]
        text_behind = text_before[self.from_character + len(self.text_removed) :]
        return text_ahead + self.text_written + text_behind

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_after: list[cell.Cell] = []
        for c in doc.cells:
            if c.unique_id != self.cell_id:
                cells_after.append(c)
                continue
            text_after = self.text_after(c.source)
            rewritten = c.with_source(text_after)
            cells_after.append(rewritten)
        applied = storydoc.Document.from_cells(cells_after, doc.path, doc.suggestions)
        return applied

    def serialize(self) -> str:
        from_character = str(self.from_character)
        attributes = {
            _FROM: from_character,
            _TEXT_REMOVED: self.text_removed,
            _TEXT_WRITTEN: self.text_written,
        }
        change_marker = suggestion.ChangeMarker(CELL_TEXT_CHANGED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellTextChanged:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        from_character = int(attributes[_FROM])
        text_removed = attributes.get(_TEXT_REMOVED, "")
        text_written = attributes.get(_TEXT_WRITTEN, "")
        change = cls(cell_id, from_character, text_removed, text_written)
        return change
