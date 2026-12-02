from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from typing import Self


class Cell(ABC):
    """One thing the document is made of, and what it says it is."""

    def __init__(self, unique_id: str) -> None:
        self._unique_id = unique_id

    @property
    def unique_id(self) -> str:
        return self._unique_id

    @abstractmethod
    def set_folded(self, folded: bool) -> None: ...

    @abstractmethod
    def get_folded(self) -> bool: ...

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
