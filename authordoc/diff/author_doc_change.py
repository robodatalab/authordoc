from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TypeVar

from authordoc.diff import author_doc_change_visitor
from authordoc.storydoc import storydoc

_Result = TypeVar("_Result")


class AuthorDocChange(ABC):
    @abstractmethod
    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result: ...

    @abstractmethod
    def invert(self) -> AuthorDocChange: ...

    @abstractmethod
    def apply(self, doc: storydoc.Document) -> storydoc.Document: ...

    @abstractmethod
    def serialize(self) -> str: ...

    @classmethod
    @abstractmethod
    def deserialize(cls, text: str, cell_id: str) -> AuthorDocChange: ...
