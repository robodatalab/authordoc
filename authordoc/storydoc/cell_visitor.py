from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from authordoc.storydoc import cells

_Result = TypeVar("_Result")


class CellVisitor(ABC, Generic[_Result]):
    @abstractmethod
    def visit_markdown(self, cell: cells.MarkdownCell) -> _Result: ...

    @abstractmethod
    def visit_chapter(self, cell: cells.ChapterCell) -> _Result: ...

    @abstractmethod
    def visit_part(self, cell: cells.PartCell) -> _Result: ...

    @abstractmethod
    def visit_divider(self, cell: cells.DividerCell) -> _Result: ...

    @abstractmethod
    def visit_title_page(self, cell: cells.TitlePageCell) -> _Result: ...

    @abstractmethod
    def visit_image(self, cell: cells.ImageCell) -> _Result: ...

    @abstractmethod
    def visit_table_of_contents(self, cell: cells.TableOfContentsCell) -> _Result: ...

    @abstractmethod
    def visit_disclaimer(self, cell: cells.DisclaimerCell) -> _Result: ...

    @abstractmethod
    def visit_about(self, cell: cells.AboutCell) -> _Result: ...

    @abstractmethod
    def visit_blurb(self, cell: cells.BlurbCell) -> _Result: ...

    @abstractmethod
    def visit_note(self, cell: cells.NoteCell) -> _Result: ...

    @abstractmethod
    def visit_recap(self, cell: cells.RecapCell) -> _Result: ...

    @abstractmethod
    def visit_salient_concept(self, cell: cells.SalientConceptCell) -> _Result: ...

    @abstractmethod
    def visit_plot(self, cell: cells.PlotCell) -> _Result: ...

    @abstractmethod
    def visit_character(self, cell: cells.CharacterCell) -> _Result: ...

    @abstractmethod
    def visit_place(self, cell: cells.PlaceCell) -> _Result: ...

    @abstractmethod
    def visit_unknown(self, cell: cells.UnknownCell) -> _Result: ...
