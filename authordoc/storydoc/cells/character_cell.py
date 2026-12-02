from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


CHARACTER = "character"

_TITLE = "title"
_CONCEPTS = "concepts"


@dataclass(frozen=True)
class CharacterCell(cell.Cell):
    title: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))
    concept_ids: Sequence[str] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "concept_ids", tuple(self.concept_ids))

    def concepts(self, document: storydoc.Document) -> list[cells.SalientConceptCell]:
        referenced_cells = [document.cell_with_id(concept_id) for concept_id in self.concept_ids]
        concepts = [referenced_cell for referenced_cell in referenced_cells if isinstance(referenced_cell, cells.SalientConceptCell)]
        return concepts

    def with_concepts(self, concepts: Sequence[cells.SalientConceptCell]) -> CharacterCell:
        concept_ids = [concept.unique_id for concept in concepts]
        updated_cell = replace(self, concept_ids=concept_ids)
        return updated_cell

    def with_source(self, source: str) -> CharacterCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> CharacterCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        concepts = ", ".join(self.concept_ids)
        all_attributes = {_TITLE: self.title, _CONCEPTS: concepts}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            CHARACTER, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> CharacterCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        serialized_concept_ids = attributes.get(_CONCEPTS, "")
        stripped_concept_ids = [
            concept_id.strip() for concept_id in serialized_concept_ids.split(",")
        ]
        concept_ids = [concept_id for concept_id in stripped_concept_ids if concept_id]
        character = cls(title, source, folded, unique_id, concept_ids)
        return character
