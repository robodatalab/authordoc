from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELL_HEADER_CHANGED = "header"

_KIND = "kind"
_BEFORE = "before-"
_AFTER = "after-"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CellHeaderChanged(author_doc_change.AuthorDocChange):
    header_before: cell.Cell
    header_after: cell.Cell

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_header_changed(self)

    def invert(self) -> CellHeaderChanged:
        inverse = CellHeaderChanged(self.header_after, self.header_before)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_after: list[cell.Cell] = []
        for c in doc.cells:
            if c.unique_id != self.header_after.unique_id:
                cells_after.append(c)
                continue
            cell_text = c.serialize()
            source = parser.deserialize_source(cell_text)
            header_text = self.header_after.serialize()
            kind = parser.deserialize_kind(header_text)
            attributes = parser.deserialize_attributes(header_text)
            folded = parser.deserialize_folded(header_text)
            updated_cell_text = parser.serialize_cell(kind, c.unique_id, attributes, folded, source)
            updated_cell_document = storydoc.Document.deserialize(updated_cell_text)
            updated_cells = updated_cell_document.cells
            cells_after.extend(updated_cells)
        updated_document = storydoc.Document.from_cells(cells_after, doc.path, doc.suggestions)
        return updated_document

    def serialize(self) -> str:
        text_before = self.header_before.serialize()
        text_after = self.header_after.serialize()
        kind = parser.deserialize_kind(text_after)
        attributes_before = parser.deserialize_attributes(text_before)
        folded_before = parser.deserialize_folded(text_before)
        if folded_before:
            attributes_before[parser.FOLDED] = parser.TRUE
        attributes_after = parser.deserialize_attributes(text_after)
        folded_after = parser.deserialize_folded(text_after)
        if folded_after:
            attributes_after[parser.FOLDED] = parser.TRUE
        prefixed_attributes_before = {f"{_BEFORE}{name}": value for name, value in attributes_before.items()}
        prefixed_attributes_after = {f"{_AFTER}{name}": value for name, value in attributes_after.items()}
        attributes = {_KIND: kind, **prefixed_attributes_before, **prefixed_attributes_after}
        change_marker = suggestion.ChangeMarker(CELL_HEADER_CHANGED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellHeaderChanged:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        kind = attributes.get(_KIND, cells.MARKDOWN)
        headers: list[cell.Cell] = []
        for prefix in (_BEFORE, _AFTER):
            header = {
                name[len(prefix) :]: value
                for name, value in attributes.items()
                if name.startswith(prefix)
            }
            folded = header.pop(parser.FOLDED, "") == parser.TRUE
            cell_text = parser.serialize_cell(kind, cell_id, header, folded, "")
            document = storydoc.Document.deserialize(cell_text)
            document_cells = document.cells
            headers.append(document_cells[0])
        change = cls(headers[0], headers[1])
        return change
