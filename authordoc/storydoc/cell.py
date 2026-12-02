from __future__ import annotations

from abc import ABC, abstractmethod


class Cell(ABC):
    """One thing the document is made of, and what it says it is."""

    _unique_id: str

    @property
    def unique_id(self) -> str:
        return self._unique_id

    @abstractmethod
    def set_source(self, source: str) -> Cell: ...

    @abstractmethod
    def set_folded(self, folded: bool) -> Cell: ...

    @abstractmethod
    def serialize(self) -> str: ...

    @classmethod
    @abstractmethod
    def deserialize(cls, text: str) -> Cell: ...
