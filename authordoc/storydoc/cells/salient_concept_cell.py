from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser


SALIENT_CONCEPT = "salient-concept"

_TITLE = "title"
_REFERENCES = "words"

_REFERENCE = re.compile(r"^\s*(?:([^:\s]+):)?([^:\s]+):(\d+)-(\d+)\s*$")


@dataclass(frozen=True)
class SalientConceptReference:
    reference_id: str
    story_word_range: cells.StoryWordRange


@dataclass(frozen=True)
class SalientConceptCell(cell.Cell):
    title: str = ""
    references: Sequence[SalientConceptReference] = ()
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        # Kept as a tuple, whatever sequence they come as, so that no one changes
        # them in place.
        object.__setattr__(self, "references", tuple(self.references))

    def with_source(self, source: str) -> SalientConceptCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> SalientConceptCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        serialized_references = [
            f"{reference.reference_id}:{reference.story_word_range.cell_id}"
            f":{reference.story_word_range.start}-{reference.story_word_range.end}"
            for reference in self.references
        ]
        references = ", ".join(serialized_references)
        all_attributes = {_TITLE: self.title, _REFERENCES: references}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            SALIENT_CONCEPT, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> SalientConceptCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        serialized_references = attributes.get(_REFERENCES, "")
        references: list[SalientConceptReference] = []
        for serialized_reference in serialized_references.split(","):
            reference_match = _REFERENCE.match(serialized_reference)
            if reference_match is None:
                continue
            reference_id = reference_match.group(1) or str(uuid4())
            cell_id = reference_match.group(2)
            start = int(reference_match.group(3))
            end = int(reference_match.group(4))
            story_word_range = cells.StoryWordRange(cell_id, start, end)
            reference = SalientConceptReference(reference_id, story_word_range)
            references.append(reference)
        salient_concept = cls(title, references, source, folded, unique_id)
        return salient_concept
