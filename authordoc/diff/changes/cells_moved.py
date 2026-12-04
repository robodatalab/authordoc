from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_registry
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc

_CELLS_MOVED = "cells_moved"

_CHANGE = "change"
_CELL_IDS_BEFORE = "cell_ids_before"
_CELL_IDS_AFTER = "cell_ids_after"

_Result = TypeVar("_Result")


@author_doc_change_registry.register
@dataclass(frozen=True)
class CellsMoved(author_doc_change.AuthorDocChange):
    cell_ids_before: list[str]
    cell_ids_after: list[str]

    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result:
        return visitor.visit_cells_moved(self)

    def invert(self) -> CellsMoved:
        inverse = CellsMoved(self.cell_ids_after, self.cell_ids_before)
        return inverse

    def apply(self, doc: storydoc.Document) -> storydoc.Document:
        cells_by_id = {cell.unique_id: cell for cell in doc.cells}
        cells = [cells_by_id[cell_id] for cell_id in self.cell_ids_after]
        updated_document = storydoc.Document.from_cells(cells, doc.path)
        return updated_document

    def serialize(self) -> str:
        fields = {
            _CHANGE: _CELLS_MOVED,
            _CELL_IDS_BEFORE: self.cell_ids_before,
            _CELL_IDS_AFTER: self.cell_ids_after,
        }
        text = json.dumps(fields, separators=(",", ":"), ensure_ascii=False)
        return text

    @classmethod
    def deserialize(cls, text: str) -> CellsMoved:
        fields = json.loads(text)
        if not isinstance(fields, dict):
            raise ValueError(f'No "{_CELLS_MOVED}" change is written as {text}')
        change_kind = fields.get(_CHANGE)
        cell_ids_before = fields.get(_CELL_IDS_BEFORE)
        cell_ids_after = fields.get(_CELL_IDS_AFTER)
        is_cells_moved = (
            change_kind == _CELLS_MOVED
            and isinstance(cell_ids_before, list)
            and isinstance(cell_ids_after, list)
            and all(isinstance(cell_id, str) for cell_id in [*cell_ids_before, *cell_ids_after])
        )
        if not is_cells_moved:
            raise ValueError(f'No "{_CELLS_MOVED}" change is written as {text}')
        change = cls(cell_ids_before, cell_ids_after)
        return change
