from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cells


SALIENT_CONCEPT = "salient-concept"


@dataclass(frozen=True)
class SalientConceptReference:
    reference_id: str
    story_word_range: cells.StoryWordRange


@dataclass(frozen=True)
class SalientConceptCell(cell.Cell):
    kind: str = field(default=SALIENT_CONCEPT, init=False)
    title: str = ""
    references: Sequence[SalientConceptReference] = ()
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        # Kept as a tuple, whatever sequence they come as, so that no one changes
        # them in place.
        object.__setattr__(self, "references", tuple(self.references))

    def with_source(self, source: str) -> SalientConceptCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> SalientConceptCell:
        return replace(self, folded=folded)

    @property
    def annotated_passages(self) -> cells.AnnotatedPassages:
        story_word_ranges = [reference.story_word_range for reference in self.references]
        annotated_passages = cells.AnnotatedPassages(self.title, story_word_ranges)
        return annotated_passages
