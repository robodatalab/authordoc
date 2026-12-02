from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from typing import Self

from authordoc.storydoc import parser

_SUGGESTION = "suggestion"


class Cell(ABC):
    """One thing the document is made of, and what it says it is."""

    def __init__(self, unique_id: str) -> None:
        self._unique_id = unique_id
        self._text_before_suggestion: str | None = None

    @property
    def unique_id(self) -> str:
        return self._unique_id

    @abstractmethod
    def set_folded(self, folded: bool) -> None: ...

    @abstractmethod
    def get_folded(self) -> bool: ...

    def start_suggestion(self) -> None:
        if self._text_before_suggestion is None:
            self._text_before_suggestion = self._serialize_impl()

    def has_suggestion(self) -> bool:
        return self._text_before_suggestion is not None

    def accept_suggestion(self) -> None:
        self._text_before_suggestion = None

    def reject_suggestion(self) -> None:
        if self._text_before_suggestion is None:
            return
        cell_before_suggestion = self._deserialize_impl(self._text_before_suggestion)
        state_before_suggestion = vars(cell_before_suggestion)
        own_state = vars(self)
        own_state.update(state_before_suggestion)

    def clone(self) -> Self:
        cloned_cell = copy.deepcopy(self)
        return cloned_cell

    def serialize(self) -> str:
        cell_text = self._serialize_impl()
        text = self._serialize_suggestion(cell_text, self._text_before_suggestion)
        return text

    @classmethod
    def deserialize(cls, text: str) -> Self:
        text_before_suggestion = cls._deserialize_suggestion(text)
        cell_text = cls._serialize_suggestion(text, None)
        deserialized_cell = cls._deserialize_impl(cell_text)
        deserialized_cell._text_before_suggestion = text_before_suggestion
        return deserialized_cell

    @abstractmethod
    def _serialize_impl(self) -> str: ...

    @classmethod
    @abstractmethod
    def _deserialize_impl(cls, text: str) -> Self: ...

    @staticmethod
    def _serialize_suggestion(cell_text: str, text_before_suggestion: str | None) -> str:
        lines = cell_text.split("\n")
        marker = lines[0]
        body_lines = lines[1:]
        kind = parser.deserialize_kind(marker)
        unique_id = parser.deserialize_unique_id(marker)
        attributes = parser.deserialize_attributes(marker)
        folded = parser.deserialize_folded(marker)
        attributes.pop(_SUGGESTION, None)
        if text_before_suggestion is not None:
            attributes[_SUGGESTION] = text_before_suggestion
        marker_with_suggestion = parser.serialize_cell(kind, unique_id, attributes, folded, "")
        text = "\n".join([marker_with_suggestion, *body_lines])
        return text

    @staticmethod
    def _deserialize_suggestion(cell_text: str) -> str | None:
        attributes = parser.deserialize_attributes(cell_text)
        text_before_suggestion = attributes.get(_SUGGESTION)
        return text_before_suggestion

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Cell):
            return NotImplemented
        if type(self) is not type(other):
            return False
        cell_text = self.serialize()
        other_cell_text = other.serialize()
        return cell_text == other_cell_text
