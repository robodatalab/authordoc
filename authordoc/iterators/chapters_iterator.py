from __future__ import annotations

from collections.abc import Iterator

from authordoc import cells
from authordoc import storydoc
from authordoc.iterators import chapter_lines_iterator


class ChaptersIterator:
    """The raw contents of chapters - stripped of comments and any other information"""

    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[tuple[str, chapter_lines_iterator.ChapterLinesIterator]]:
        chapters_found = 0
        title: str | None = None
        cells_of_the_chapter: list[cells.Cell] = []
        for cell in self._document.cells:
            if isinstance(cell, cells.ChapterCell):
                if title is not None:
                    chapter_lines = chapter_lines_iterator.ChapterLinesIterator(
                        self._document, cells_of_the_chapter
                    )
                    yield title, chapter_lines
                chapters_found += 1
                title = cell.title or f"Chapter {chapters_found}"
                cells_of_the_chapter = []
            elif title is not None:
                cells_of_the_chapter.append(cell)
        if title is not None:
            chapter_lines = chapter_lines_iterator.ChapterLinesIterator(
                self._document, cells_of_the_chapter
            )
            yield title, chapter_lines
