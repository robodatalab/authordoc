from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_registry
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc

_CELL_HEADER_CHANGED = "cell_header_changed"

_CHANGE = "change"
_HEADER_BEFORE = "header_before"
_HEADER_AFTER = "header_after"

_Result = TypeVar("_Result")


@author_doc_change_registry.register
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
        updated_document = storydoc.Document.from_cells(cells_after, doc.path)
        return updated_document

    def serialize(self) -> str:
        header_text_before = self.header_before.serialize()
        header_text_after = self.header_after.serialize()
        fields = {
            _CHANGE: _CELL_HEADER_CHANGED,
            _HEADER_BEFORE: header_text_before,
            _HEADER_AFTER: header_text_after,
        }
        text = json.dumps(fields, separators=(",", ":"), ensure_ascii=False)
        return text

    @classmethod
    def deserialize(cls, text: str) -> CellHeaderChanged:
        fields = json.loads(text)
        if not isinstance(fields, dict):
            raise ValueError(f'No "{_CELL_HEADER_CHANGED}" change is written as {text}')
        change_kind = fields.get(_CHANGE)
        header_text_before = fields.get(_HEADER_BEFORE)
        header_text_after = fields.get(_HEADER_AFTER)
        is_cell_header_changed = (
            change_kind == _CELL_HEADER_CHANGED
            and isinstance(header_text_before, str)
            and isinstance(header_text_after, str)
        )
        if not is_cell_header_changed:
            raise ValueError(f'No "{_CELL_HEADER_CHANGED}" change is written as {text}')
        header_document_before = storydoc.Document.deserialize(header_text_before)
        header_document_after = storydoc.Document.deserialize(header_text_after)
        header_cells_before = header_document_before.cells
        header_cells_after = header_document_after.cells
        if not header_cells_before or not header_cells_after:
            raise ValueError(f'No "{_CELL_HEADER_CHANGED}" change is written as {text}')
        header_before = header_cells_before[0]
        header_after = header_cells_after[0]
        change = cls(header_before, header_after)
        return change
