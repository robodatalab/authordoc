from __future__ import annotations

from collections.abc import Sequence
from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


CHARACTER = "character"

_TITLE = "title"
_CONCEPTS = "concepts"


@cell_registry.register(CHARACTER)
class CharacterCell(cell.Cell):
    def __init__(
        self,
        title: str = "",
        backstory: str = "",
        folded: bool = False,
        unique_id: str | None = None,
        concept_ids: Sequence[str] = (),
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._title = title
        self._backstory = backstory
        self._folded = folded
        self._concept_ids = tuple(concept_ids)

    @property
    def title(self) -> str:
        return self._title

    @property
    def backstory(self) -> str:
        return self._backstory

    @property
    def concept_ids(self) -> Sequence[str]:
        return self._concept_ids

    def concepts(self, document: storydoc.Document) -> list[cells.SalientConceptCell]:
        referenced_cells = [document.cell_with_id(concept_id) for concept_id in self.concept_ids]
        concepts = [referenced_cell for referenced_cell in referenced_cells if isinstance(referenced_cell, cells.SalientConceptCell)]
        return concepts

    def set_concepts(self, concepts: Sequence[cells.SalientConceptCell]) -> None:
        concept_ids = [concept.unique_id for concept in concepts]
        self._concept_ids = tuple(concept_ids)

    def set_backstory(self, backstory: str) -> None:
        self._backstory = backstory

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        concepts = ", ".join(self.concept_ids)
        all_attributes = {_TITLE: self.title, _CONCEPTS: concepts}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            CHARACTER, self.unique_id, attributes, self._folded, self.backstory
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != CHARACTER:
            raise ValueError(f'No "{CHARACTER}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        backstory = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        serialized_concept_ids = attributes.get(_CONCEPTS, "")
        stripped_concept_ids = [
            concept_id.strip() for concept_id in serialized_concept_ids.split(",")
        ]
        concept_ids = [concept_id for concept_id in stripped_concept_ids if concept_id]
        character = cls(title, backstory, folded, unique_id, concept_ids)
        return character
