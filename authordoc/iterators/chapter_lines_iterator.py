from __future__ import annotations

from collections.abc import Iterator

from authordoc import cells
from authordoc import storydoc
from authordoc.iterators import story_lines_iterator


class ChapterLinesIterator:
    def __init__(self, document: storydoc.Document, cells: list[cells.Cell]) -> None:
        self._document = document
        self._cells = cells

    def __iter__(self) -> Iterator[tuple[int, str]]:
        for cell in self._cells:
            if cell.at is None:
                continue
            first, final = cell.at
            lines_of_the_cell = story_lines_iterator.StoryLinesIterator(self._document, first, final)
            yield from lines_of_the_cell

    def text(self) -> str:
        lines = [line for _, line in self]
        return "\n".join(lines)
