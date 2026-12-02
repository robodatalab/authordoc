from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from authordoc.iterators import story_words_iterator
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


@dataclass(frozen=True)
class StoryWordRangeInTheStory(cells.StoryWordRange):
    passage_id: str
    words_it_covers: str


@dataclass(frozen=True)
class StoryAnnotationInTheStory:
    annotation_cell_id: str
    title: str
    description: str
    passages: list[StoryWordRangeInTheStory]


class StoryAnnotationsIterator:
    def __init__(self, document: storydoc.Document, cell_kind: str) -> None:
        self._document = document
        self._cell_kind = cell_kind

    def __iter__(self) -> Iterator[StoryAnnotationInTheStory]:
        all_story_words = story_words_iterator.StoryWordsIterator(self._document)
        story_words = list(all_story_words)
        for cell in self._document.cells:
            cell_text = cell.serialize()
            kind = parser.deserialize_kind(cell_text)
            if kind != self._cell_kind:
                continue
            passage_ranges: list[tuple[str, cells.StoryWordRange]] = []
            if isinstance(cell, cells.SalientConceptCell):
                description = cell.source
                for reference in cell.references:
                    passage_range = (reference.reference_id, reference.story_word_range)
                    passage_ranges.append(passage_range)
            elif isinstance(cell, cells.PlotCell):
                description = cell.overview
                for node in cell.nodes:
                    if node.story_word_range is not None:
                        passage_range = (node.node_id, node.story_word_range)
                        passage_ranges.append(passage_range)
            else:
                continue
            passages: list[StoryWordRangeInTheStory] = []
            for passage_id, story_word_range in passage_ranges:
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
                    passage_id,
                    words_it_covers,
                )
                passages.append(passage)
            annotation = StoryAnnotationInTheStory(
                cell.unique_id, cell.title, description, passages
            )
            yield annotation
