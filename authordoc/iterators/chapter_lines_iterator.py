from __future__ import annotations

from collections.abc import Iterator

from authordoc.iterators import story_lines_iterator
from authordoc.storydoc import cell
from authordoc.storydoc import storydoc


class ChapterLinesIterator:
    def __init__(self, document: storydoc.Document, cells: list[cell.Cell]) -> None:
        self._document = document
        self._cells = cells

    def __iter__(self) -> Iterator[tuple[int, str]]:
        for c in self._cells:
            if c.at is None:
                continue
            first, final = c.at
            lines_of_the_cell = story_lines_iterator.StoryLinesIterator(self._document, first, final)
            yield from lines_of_the_cell

    def text(self) -> str:
        lines = [line for _, line in self]
        return "\n".join(lines)
