from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc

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
        updated_document = storydoc.Document.from_cells(cells_after, doc.path)
        return updated_document
