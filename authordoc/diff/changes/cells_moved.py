from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


CELLS_MOVED = "moved"

_CELL_IDS_BEFORE = "before"
_CELL_IDS_AFTER = "after"
_CELL_IDS_SEPARATOR = ","

_Result = TypeVar("_Result")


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
        updated_document = storydoc.Document.from_cells(cells, doc.path, doc.suggestions)
        return updated_document

    def serialize(self) -> str:
        cell_ids_before = _CELL_IDS_SEPARATOR.join(self.cell_ids_before)
        cell_ids_after = _CELL_IDS_SEPARATOR.join(self.cell_ids_after)
        attributes = {_CELL_IDS_BEFORE: cell_ids_before, _CELL_IDS_AFTER: cell_ids_after}
        change_marker = suggestion.ChangeMarker(CELLS_MOVED, attributes)
        text = change_marker.serialize()
        return text

    @classmethod
    def deserialize(cls, text: str, cell_id: str) -> CellsMoved:
        change_marker = suggestion.ChangeMarker.deserialize(text)
        attributes = change_marker.attributes
        serialized_cell_ids_before = attributes.get(_CELL_IDS_BEFORE, "")
        serialized_cell_ids_after = attributes.get(_CELL_IDS_AFTER, "")
        cell_ids_before = serialized_cell_ids_before.split(_CELL_IDS_SEPARATOR)
        cell_ids_after = serialized_cell_ids_after.split(_CELL_IDS_SEPARATOR)
        change = cls(cell_ids_before, cell_ids_after)
        return change
