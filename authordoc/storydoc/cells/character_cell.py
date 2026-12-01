from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from typing import TypeVar
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_visitor
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


CHARACTER = "character"

_Result = TypeVar("_Result")


@dataclass(frozen=True)
class CharacterCell(cell.Cell):
    kind: str = field(default=CHARACTER, init=False)
    title: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))
    _concepts: Sequence[str] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "_concepts", tuple(self._concepts))

    def concepts(self, document: storydoc.Document) -> list[cells.SalientConceptCell]:
        referenced = [document.cell_with_id(concept_id) for concept_id in self._concepts]
        concepts = [held for held in referenced if isinstance(held, cells.SalientConceptCell)]
        return concepts

    def with_concepts(self, concepts: Sequence[cells.SalientConceptCell]) -> CharacterCell:
        concept_ids = [concept.unique_id for concept in concepts]
        supporting = replace(self, _concepts=concept_ids)
        return supporting

    def with_source(self, source: str) -> CharacterCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> CharacterCell:
        return replace(self, folded=folded)

    def accept(self, visitor: cell_visitor.CellVisitor[_Result]) -> _Result:
        return visitor.visit_character(self)
