from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING

from authordoc.cells.story_word_range import StoryWordRange
from authordoc.iterators.prose_cells_iterator import ProseCellsIterator
from authordoc.iterators.text_words_iterator import TextWordsIterator

if TYPE_CHECKING:
    from authordoc.storydoc import Document


@dataclass(frozen=True)
class StoryWord:
    number: int
    cell_id: str
    text: str
    start_character_offset_in_cell: int
    end_character_offset_in_cell: int


@dataclass(frozen=True)
class StoryTextSpan:
    cell_id: str
    start_character_offset_in_cell: int
    end_character_offset_in_cell: int


class StoryWordsIterator:
    def __init__(self, document: Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[StoryWord]:
        number = 0
        prose_cells = ProseCellsIterator(self._document)
        for cell in prose_cells:
            text_words = TextWordsIterator(cell.source)
            for word in text_words:
                yield StoryWord(
                    number,
                    cell.unique_id,
                    word.text,
                    word.start_character_offset,
                    word.end_character_offset,
                )
                number += 1

    def text(self, story_word_range: StoryWordRange) -> str:
        spans = self.spans(story_word_range)
        texts_of_the_cells: list[str] = []
        for span in spans:
            cell = self._document.cell_with_id(span.cell_id)
            start = span.start_character_offset_in_cell
            end = span.end_character_offset_in_cell
            text_of_the_cell = cell.source[start:end] if cell else ""
            texts_of_the_cells.append(text_of_the_cell)
        return "\n\n".join(texts_of_the_cells)

    def spans(self, story_word_range: StoryWordRange) -> list[StoryTextSpan]:
        prose_cells = ProseCellsIterator(self._document)
        prose_cell_ids = [cell.unique_id for cell in prose_cells]
        if story_word_range.cell_id not in prose_cell_ids:
            return []
        span = StoryTextSpan(story_word_range.cell_id, story_word_range.start, story_word_range.end)
        return [span]

    def range_between(
        self,
        cell_id: str,
        start_character_offset_in_cell: int,
        end_character_offset_in_cell: int,
    ) -> StoryWordRange | None:
        words_touched = [
            word
            for word in self
            if word.cell_id == cell_id
            and word.start_character_offset_in_cell < end_character_offset_in_cell
            and start_character_offset_in_cell < word.end_character_offset_in_cell
        ]
        if not words_touched:
            return None
        first_word = words_touched[0]
        last_word = words_touched[-1]
        story_word_range = StoryWordRange(
            cell_id,
            first_word.start_character_offset_in_cell,
            last_word.end_character_offset_in_cell,
        )
        return story_word_range
