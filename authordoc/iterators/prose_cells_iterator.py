from __future__ import annotations

from collections.abc import Iterator

from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class ProseCellsIterator:
    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[cells.MarkdownCell]:
        for cell in self._document.cells:
            if isinstance(cell, cells.MarkdownCell):
                yield cell
