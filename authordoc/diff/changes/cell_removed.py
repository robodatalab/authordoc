from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_added
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELL_REMOVED = "removed"

_AT = "at"
_KIND = "kind"
_TEXT = "text"
_BEFORE = "before-"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellRemoved(author_doc_change.AuthorDocChange):
    cell_index: int
    cell: cell.Cell
    suggestion: suggestion.Suggestion | None = None

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_removed(self)

    def invert(self) -> cell_added.CellAdded:
        inverse = cell_added.CellAdded(self.cell_index, self.cell, self.suggestion)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_before = doc.cells
        leading_cells = cells_before[: self.cell_index]
        trailing_cells = cells_before[self.cell_index + 1 :]
        cells_after = [*leading_cells, *trailing_cells]
        remaining_cell_ids = {c.unique_id for c in cells_after}
        remaining_suggestions = [
            suggestion for suggestion in doc.suggestions if suggestion.cell_id in remaining_cell_ids
        ]
        updated_document = storydoc.Document.from_cells(cells_after, doc.path, remaining_suggestions)
        return updated_document

    def serialize(self) -> str:
        cell_text = self.cell.serialize()
        kind = parser.deserialize_kind(cell_text)
        header = parser.deserialize_attributes(cell_text)
        folded = parser.deserialize_folded(cell_text)
        if folded:
            header[parser.FOLDED] = parser.TRUE
        prefixed_header = {f"{_BEFORE}{name}": value for name, value in header.items()}
        cell_index = str(self.cell_index)
        source = parser.deserialize_source(cell_text)
        attributes = {_AT: cell_index, _KIND: kind, _TEXT: source, **prefixed_header}
        change_marker = suggestion.ChangeMarker(CELL_REMOVED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellRemoved:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        cell_index = int(attributes[_AT])
        kind = attributes.get(_KIND, cells.MARKDOWN)
        source = attributes.get(_TEXT, "")
        header = {
            name[len(_BEFORE) :]: value
            for name, value in attributes.items()
            if name.startswith(_BEFORE)
        }
        folded = header.pop(parser.FOLDED, "") == parser.TRUE
        cell_text = parser.serialize_cell(kind, cell_id, header, folded, source)
        document = storydoc.Document.deserialize(cell_text)
        document_cells = document.cells
        change = cls(cell_index, document_cells[0])
        return change
