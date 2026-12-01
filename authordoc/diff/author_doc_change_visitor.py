from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from authordoc import diff

_Result = TypeVar("_Result")


class AuthorDocChangeVisitor(ABC, Generic[_Result]):
    @abstractmethod
    def visit_cell_added(self, cell_added: diff.CellAdded) -> _Result: ...

    @abstractmethod
    def visit_cell_removed(self, cell_removed: diff.CellRemoved) -> _Result: ...

    @abstractmethod
    def visit_cells_moved(self, cells_moved: diff.CellsMoved) -> _Result: ...

    @abstractmethod
    def visit_cell_header_changed(self, cell_header_changed: diff.CellHeaderChanged) -> _Result: ...

    @abstractmethod
    def visit_cell_text_changed(self, cell_text_changed: diff.CellTextChanged) -> _Result: ...

    @abstractmethod
    def visit_cell_suggestion_changed(self, cell_suggestion_changed: diff.CellSuggestionChanged) -> _Result: ...
