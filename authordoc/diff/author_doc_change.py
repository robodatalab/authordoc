from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TypeVar

from authordoc import storydoc
from authordoc.diff import author_doc_change_visitor

_Result = TypeVar("_Result")


class AuthorDocChange(ABC):
    @abstractmethod
    def accept(self, visitor: author_doc_change_visitor.AuthorDocChangeVisitor[_Result]) -> _Result: ...

    @abstractmethod
    def invert(self) -> AuthorDocChange: ...

    @abstractmethod
    def apply(self, doc: storydoc.Document) -> storydoc.Document: ...

