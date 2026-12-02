from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import storydoc


PLACE = "place"


@dataclass(frozen=True)
class PlaceCell(cell.Cell):
    kind: str = field(default=PLACE, init=False)
    title: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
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
