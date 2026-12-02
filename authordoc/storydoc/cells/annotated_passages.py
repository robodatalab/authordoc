from __future__ import annotations

from dataclasses import dataclass

from authordoc.storydoc import cells


@dataclass(frozen=True)
class AnnotatedPassages:
    title: str
    story_word_ranges: list[cells.StoryWordRange]
