from __future__ import annotations

from collections.abc import Iterator

from authordoc.iterators import chapter_lines_iterator
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class ChaptersIterator:
    """The raw contents of chapters - stripped of comments and any other information"""

    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[tuple[str, chapter_lines_iterator.ChapterLinesIterator]]:
        chapter_count = 0
        title: str | None = None
        chapter_cells: list[cell.Cell] = []
        for c in self._document.cells:
            if isinstance(c, cells.ChapterCell):
                if title is not None:
                    chapter_lines = chapter_lines_iterator.ChapterLinesIterator(
                        self._document, chapter_cells
                    )
                    yield title, chapter_lines
                chapter_count += 1
                title = c.title or f"Chapter {chapter_count}"
                chapter_cells = []
            elif title is not None:
                chapter_cells.append(c)
        if title is not None:
            chapter_lines = chapter_lines_iterator.ChapterLinesIterator(
                self._document, chapter_cells
            )
            yield title, chapter_lines
