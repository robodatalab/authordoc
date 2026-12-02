from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from typing import Self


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
            self._text_before_suggestion = self.serialize()

    def has_suggestion(self) -> bool:
        return self._text_before_suggestion is not None

    def accept_suggestion(self) -> None:
        self._text_before_suggestion = None

    def reject_suggestion(self) -> None:
        if self._text_before_suggestion is None:
            return
        cell_before_suggestion = self.deserialize(self._text_before_suggestion)
        state_before_suggestion = vars(cell_before_suggestion)
        own_state = vars(self)
        own_state.update(state_before_suggestion)

    def clone(self) -> Self:
        cloned_cell = copy.deepcopy(self)
        return cloned_cell

    @abstractmethod
    def serialize(self) -> str: ...

    @classmethod
    @abstractmethod
    def deserialize(cls, text: str) -> Cell: ...

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Cell):
            return NotImplemented
        if type(self) is not type(other):
            return False
        cell_text = self.serialize()
        other_cell_text = other.serialize()
        return cell_text == other_cell_text
