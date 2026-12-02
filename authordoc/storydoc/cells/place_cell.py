from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


PLACE = "place"

_TITLE = "title"
_PARENT = "parent"


@dataclass(frozen=True)
class PlaceCell(cell.Cell):
    title: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))
    parent_id: str = ""

    def parent(self, document: storydoc.Document) -> PlaceCell | None:
        referenced_cell = document.cell_with_id(self.parent_id)
        parent = referenced_cell if isinstance(referenced_cell, PlaceCell) else None
        return parent

    def ancestors(self, document: storydoc.Document) -> list[PlaceCell]:
        ancestors: list[PlaceCell] = []
        parent = self.parent(document)
        while parent is not None:
            ancestor = parent
            is_cycle = ancestor.unique_id == self.unique_id or any(
                visited_ancestor.unique_id == ancestor.unique_id for visited_ancestor in ancestors
            )
            if is_cycle:
                return []
            ancestors.append(ancestor)
            parent = ancestor.parent(document)
        return ancestors

    def children(self, document: storydoc.Document) -> list[PlaceCell]:
        places = [document_cell for document_cell in document.cells if isinstance(document_cell, PlaceCell)]
        children: list[PlaceCell] = []
        for place in places:
            ancestors = place.ancestors(document)
            if ancestors and ancestors[0].unique_id == self.unique_id:
                children.append(place)
        return children

    def with_parent(self, parent: PlaceCell | None) -> PlaceCell:
        parent_id = "" if parent is None else parent.unique_id
        updated_cell = replace(self, parent_id=parent_id)
        return updated_cell

    def with_source(self, source: str) -> PlaceCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> PlaceCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {_TITLE: self.title, _PARENT: self.parent_id}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            PLACE, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> PlaceCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        parent_id = attributes.get(_PARENT, "")
        place = cls(title, source, folded, unique_id, parent_id)
        return place
