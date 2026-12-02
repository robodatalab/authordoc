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
        referenced = document.cell_with_id(self.parent_id)
        parent = referenced if isinstance(referenced, PlaceCell) else None
        return parent

    def ancestors(self, document: storydoc.Document) -> list[PlaceCell]:
        ancestors: list[PlaceCell] = []
        parent = self.parent(document)
        while parent is not None:
            reached = parent
            is_a_cycle = reached.unique_id == self.unique_id or any(
                outer.unique_id == reached.unique_id for outer in ancestors
            )
            if is_a_cycle:
                return []
            ancestors.append(reached)
            parent = reached.parent(document)
        return ancestors

    def children(self, document: storydoc.Document) -> list[PlaceCell]:
        places = [held for held in document.cells if isinstance(held, PlaceCell)]
        children: list[PlaceCell] = []
        for place in places:
            ancestors = place.ancestors(document)
            if ancestors and ancestors[0].unique_id == self.unique_id:
                children.append(place)
        return children

    def with_parent(self, parent: PlaceCell | None) -> PlaceCell:
        parent_id = "" if parent is None else parent.unique_id
        placed = replace(self, parent_id=parent_id)
        return placed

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
