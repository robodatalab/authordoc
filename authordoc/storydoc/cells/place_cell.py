from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


PLACE = "place"

_TITLE = "title"
_PARENT = "parent"


@cell_registry.register(PLACE)
class PlaceCell(cell.Cell):
    def __init__(
        self,
        title: str = "",
        description: str = "",
        folded: bool = False,
        unique_id: str | None = None,
        parent_id: str = "",
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._title = title
        self._description = description
        self._folded = folded
        self._parent_id = parent_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def description(self) -> str:
        return self._description

    @property
    def parent_id(self) -> str:
        return self._parent_id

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

    def set_parent(self, parent: PlaceCell | None) -> None:
        parent_id = "" if parent is None else parent.unique_id
        self._parent_id = parent_id

    def set_description(self, description: str) -> None:
        self._description = description

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        all_attributes = {_TITLE: self.title, _PARENT: self.parent_id}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            PLACE, self.unique_id, attributes, self._folded, self.description
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != PLACE:
            raise ValueError(f'No "{PLACE}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        description = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        parent_id = attributes.get(_PARENT, "")
        place = cls(title, description, folded, unique_id, parent_id)
        return place
