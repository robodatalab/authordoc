from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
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


@cell_registry.register(SALIENT_CONCEPT)
class SalientConceptCell(cell.Cell):
    def __init__(
        self,
        title: str = "",
        references: Sequence[SalientConceptReference] = (),
        description: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._title = title
        self._references = tuple(references)
        self._description = description
        self._folded = folded

    @property
    def title(self) -> str:
        return self._title

    @property
    def references(self) -> Sequence[SalientConceptReference]:
        return self._references

    def set_references(self, references: Sequence[SalientConceptReference]) -> None:
        self._references = tuple(references)

    @property
    def description(self) -> str:
        return self._description

    def set_description(self, description: str) -> None:
        self._description = description

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        serialized_references = [
            f"{reference.reference_id}:{reference.story_word_range.cell_id}"
            f":{reference.story_word_range.start}-{reference.story_word_range.end}"
            for reference in self.references
        ]
        references = ", ".join(serialized_references)
        all_attributes = {_TITLE: self.title, _REFERENCES: references}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            SALIENT_CONCEPT, self.unique_id, attributes, self._folded, self.description
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != SALIENT_CONCEPT:
            raise ValueError(f'No "{SALIENT_CONCEPT}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        description = parser.deserialize_source(text)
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
        salient_concept = cls(title, references, description, folded, unique_id)
        return salient_concept
