from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_removed
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELL_ADDED = "added"

_AT = "at"
_KIND = "kind"
_TEXT = "text"
_AFTER = "after-"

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

    def serialize(self) -> str:
        cell_text = self.cell.serialize()
        kind = parser.deserialize_kind(cell_text)
        header = parser.deserialize_attributes(cell_text)
        if self.cell.folded:
            header[parser.FOLDED] = parser.TRUE
        prefixed_header = {f"{_AFTER}{name}": value for name, value in header.items()}
        cell_index = str(self.cell_index)
        attributes = {_AT: cell_index, _KIND: kind, _TEXT: self.cell.source, **prefixed_header}
        change_marker = suggestion.ChangeMarker(CELL_ADDED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellAdded:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        cell_index = int(attributes[_AT])
        kind = attributes.get(_KIND, cells.MARKDOWN)
        source = attributes.get(_TEXT, "")
        header = {
            name[len(_AFTER) :]: value
            for name, value in attributes.items()
            if name.startswith(_AFTER)
        }
        folded = header.pop(parser.FOLDED, "") == parser.TRUE
        cell_text = parser.serialize_cell(kind, cell_id, header, folded, source)
        document = storydoc.Document.deserialize(cell_text)
        cells_of_the_document = document.cells
        change = cls(cell_index, cells_of_the_document[0])
        return change
