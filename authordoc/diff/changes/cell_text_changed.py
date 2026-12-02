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
class CellTextChanged(author_doc_change.AuthorDocChange):
    cell_id: str
    from_character: int
    text_removed: str
    text_written: str

    @classmethod
    def from_texts(cls, cell_id: str, text_before: str, text_after: str) -> CellTextChanged:
        common_prefix_length = 0
        while (
            common_prefix_length < len(text_before)
            and common_prefix_length < len(text_after)
            and text_before[common_prefix_length] == text_after[common_prefix_length]
        ):
            common_prefix_length += 1
        common_suffix_length = 0
        while (
            common_suffix_length < len(text_before) - common_prefix_length
            and common_suffix_length < len(text_after) - common_prefix_length
            and text_before[len(text_before) - 1 - common_suffix_length]
            == text_after[len(text_after) - 1 - common_suffix_length]
        ):
            common_suffix_length += 1
        text_removed = text_before[common_prefix_length : len(text_before) - common_suffix_length]
        text_written = text_after[common_prefix_length : len(text_after) - common_suffix_length]
        change = cls(cell_id, common_prefix_length, text_removed, text_written)
        return change

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_text_changed(self)

    def invert(self) -> CellTextChanged:
        inverse = CellTextChanged(self.cell_id, self.from_character, self.text_written, self.text_removed)
        return inverse

    def text_after(self, text_before: str) -> str:
        prefix = text_before[: self.from_character]
        suffix = text_before[self.from_character + len(self.text_removed) :]
        return prefix + self.text_written + suffix

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_after: list[cell.Cell] = []
        for c in doc.cells:
            if c.unique_id != self.cell_id:
                cells_after.append(c)
                continue
            cell_text = c.serialize()
            text_before = parser.deserialize_source(cell_text)
            text_after = self.text_after(text_before)
            kind = parser.deserialize_kind(cell_text)
            attributes = parser.deserialize_attributes(cell_text)
            folded = parser.deserialize_folded(cell_text)
            updated_cell_text = parser.serialize_cell(kind, c.unique_id, attributes, folded, text_after)
            updated_cell_document = storydoc.Document.deserialize(updated_cell_text)
            updated_cells = updated_cell_document.cells
            cells_after.extend(updated_cells)
        updated_document = storydoc.Document.from_cells(cells_after, doc.path)
        return updated_document
