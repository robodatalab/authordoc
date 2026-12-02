from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from authordoc.iterators import prose_cells_iterator
from authordoc.iterators import text_words_iterator
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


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
    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[StoryWord]:
        number = 0
        prose_cells = prose_cells_iterator.ProseCellsIterator(self._document)
        for cell in prose_cells:
            text_words = text_words_iterator.TextWordsIterator(cell.markdown_text)
            for word in text_words:
                yield StoryWord(
                    number,
                    cell.unique_id,
                    word.text,
                    word.start_character_offset,
                    word.end_character_offset,
                )
                number += 1

    def text(self, story_word_range: cells.StoryWordRange) -> str:
        spans = self.spans(story_word_range)
        cell_texts: list[str] = []
        for span in spans:
            cell = self._document.cell_with_id(span.cell_id)
            start = span.start_character_offset_in_cell
            end = span.end_character_offset_in_cell
            cell_text = cell.markdown_text[start:end] if isinstance(cell, cells.MarkdownCell) else ""
            cell_texts.append(cell_text)
        return "\n\n".join(cell_texts)

    def spans(self, story_word_range: cells.StoryWordRange) -> list[StoryTextSpan]:
        prose_cells = prose_cells_iterator.ProseCellsIterator(self._document)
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
    ) -> cells.StoryWordRange | None:
        overlapping_words = [
            word
            for word in self
            if word.cell_id == cell_id
            and word.start_character_offset_in_cell < end_character_offset_in_cell
            and start_character_offset_in_cell < word.end_character_offset_in_cell
        ]
        if not overlapping_words:
            return None
        first_word = overlapping_words[0]
        last_word = overlapping_words[-1]
        story_word_range = cells.StoryWordRange(
            cell_id,
            first_word.start_character_offset_in_cell,
            last_word.end_character_offset_in_cell,
        )
        return story_word_range
