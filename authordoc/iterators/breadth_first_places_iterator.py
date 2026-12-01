from __future__ import annotations

from collections import deque
from collections.abc import Iterator

from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class BreadthFirstPlacesIterator:
    def __init__(self, document: storydoc.Document, place: cells.PlaceCell) -> None:
        self._document = document
        self._place = place

    def __iter__(self) -> Iterator[cells.PlaceCell]:
        places_to_visit: deque[cells.PlaceCell] = deque([self._place])
        while places_to_visit:
            visiting = places_to_visit.popleft()
            children = visiting.children(self._document)
            yield from children
            places_to_visit.extend(children)
