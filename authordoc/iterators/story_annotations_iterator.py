from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from authordoc.cells.story_word_range import StoryWordRange
from authordoc.iterators.story_words_iterator import StoryWordsIterator
from authordoc.storydoc import Document
from authordoc.visitors.annotated_passages_of import AnnotatedPassagesOf


@dataclass(frozen=True)
class StoryWordRangeInTheStory(StoryWordRange):
    words_it_covers: str


@dataclass(frozen=True)
class StoryAnnotationInTheStory:
    annotation_cell_id: str
    title: str
    description: str
    passages: list[StoryWordRangeInTheStory]


class StoryAnnotationsIterator:
    def __init__(self, document: Document, cell_kind: str) -> None:
        self._document = document
        self._cell_kind = cell_kind

    def __iter__(self) -> Iterator[StoryAnnotationInTheStory]:
        story_words_iterator = StoryWordsIterator(self._document)
        story_words = list(story_words_iterator)
        annotated_passages_of = AnnotatedPassagesOf()
        for cell in self._document.cells:
            if cell.kind != self._cell_kind:
                continue
            annotated = cell.accept(annotated_passages_of)
            if annotated is None:
                continue
            passages: list[StoryWordRangeInTheStory] = []
            for story_word_range in annotated.story_word_ranges:
                words_covered = [
                    word.text
                    for word in story_words
                    if word.cell_id == story_word_range.cell_id
                    and word.start_character_offset_in_cell < story_word_range.end
                    and story_word_range.start < word.end_character_offset_in_cell
                ]
                words_it_covers = " ".join(words_covered)
                passage = StoryWordRangeInTheStory(
                    story_word_range.cell_id,
                    story_word_range.start,
                    story_word_range.end,
                    words_it_covers,
                )
                passages.append(passage)
            yield StoryAnnotationInTheStory(
                cell.unique_id, annotated.title, cell.source, passages
            )
