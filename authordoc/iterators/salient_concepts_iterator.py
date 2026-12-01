from __future__ import annotations

from collections.abc import Iterator

from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class SalientConceptsIterator:
    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[cells.SalientConceptCell]:
        for cell in self._document.cells:
            if isinstance(cell, cells.SalientConceptCell):
                yield cell
