from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_registry
from authordoc.diff import author_doc_change_visitor
from authordoc.diff.changes import cell_removed
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc

_CELL_ADDED = "cell_added"

_CHANGE = "change"
_CELL_INDEX = "cell_index"
_CELL = "cell"

_Result = TypeVar("_Result")


@author_doc_change_registry.register
@dataclass(frozen=True)
class CellAdded(author_doc_change.AuthorDocChange):
    cell_index: int
    cell: cell.Cell

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cell_added(self)

    def invert(self) -> cell_removed.CellRemoved:
        inverse = cell_removed.CellRemoved(self.cell_index, self.cell)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_before = doc.cells
        leading_cells = cells_before[: self.cell_index]
        trailing_cells = cells_before[self.cell_index :]
        cells_after = [*leading_cells, self.cell, *trailing_cells]
        updated_document = storydoc.Document.from_cells(cells_after, doc.path)
        return updated_document

    def serialize(self) -> str:
        cell_text = self.cell.serialize()
        fields = {_CHANGE: _CELL_ADDED, _CELL_INDEX: self.cell_index, _CELL: cell_text}
        text = json.dumps(fields, separators=(",", ":"), ensure_ascii=False)
        return text

    @classmethod
    def deserialize(cls, text: str) -> CellAdded:
        fields = json.loads(text)
        if not isinstance(fields, dict):
            raise ValueError(f'No "{_CELL_ADDED}" change is written as {text}')
        change_kind = fields.get(_CHANGE)
        cell_index = fields.get(_CELL_INDEX)
        cell_text = fields.get(_CELL)
        is_cell_added = (
            change_kind == _CELL_ADDED
            and type(cell_index) is int
            and isinstance(cell_text, str)
        )
        if not is_cell_added:
            raise ValueError(f'No "{_CELL_ADDED}" change is written as {text}')
        cell_document = storydoc.Document.deserialize(cell_text)
        cell_document_cells = cell_document.cells
        if not cell_document_cells:
            raise ValueError(f'No "{_CELL_ADDED}" change is written as {text}')
        added_cell = cell_document_cells[0]
        change = cls(cell_index, added_cell)
        return change
