from __future__ import annotations

from collections.abc import Iterator

from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class DepthFirstPlacesIterator:
    def __init__(self, document: storydoc.Document, place: cells.PlaceCell) -> None:
        self._document = document
        self._place = place

    def __iter__(self) -> Iterator[cells.PlaceCell]:
        children = self._place.children(self._document)
        for child in children:
            yield child
            places_within_the_child = DepthFirstPlacesIterator(self._document, child)
            yield from places_within_the_child
