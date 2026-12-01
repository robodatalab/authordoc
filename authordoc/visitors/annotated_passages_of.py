from __future__ import annotations

from dataclasses import dataclass

from authordoc.storydoc import cell_visitor
from authordoc.storydoc import cells


@dataclass(frozen=True)
class AnnotatedPassages:
    title: str
    story_word_ranges: list[cells.StoryWordRange]


class AnnotatedPassagesOf(cell_visitor.CellVisitor["AnnotatedPassages | None"]):
    def visit_salient_concept(self, cell: cells.SalientConceptCell) -> AnnotatedPassages:
        story_word_ranges = [
            reference.story_word_range for reference in cell.references
        ]
        return AnnotatedPassages(cell.title, story_word_ranges)

    # Only an event that story text tells has a passage.
    def visit_plot(self, cell: cells.PlotCell) -> AnnotatedPassages:
        story_word_ranges = [
            node.story_word_range
            for node in cell.nodes
            if node.story_word_range is not None
        ]
        return AnnotatedPassages(cell.title, story_word_ranges)

    def visit_markdown(self, cell: cells.MarkdownCell) -> None:
        return None

    def visit_chapter(self, cell: cells.ChapterCell) -> None:
        return None

    def visit_part(self, cell: cells.PartCell) -> None:
        return None

    def visit_divider(self, cell: cells.DividerCell) -> None:
        return None

    def visit_title_page(self, cell: cells.TitlePageCell) -> None:
        return None

    def visit_image(self, cell: cells.ImageCell) -> None:
        return None

    def visit_table_of_contents(self, cell: cells.TableOfContentsCell) -> None:
        return None

    def visit_disclaimer(self, cell: cells.DisclaimerCell) -> None:
        return None

    def visit_about(self, cell: cells.AboutCell) -> None:
        return None

    def visit_blurb(self, cell: cells.BlurbCell) -> None:
        return None

    def visit_note(self, cell: cells.NoteCell) -> None:
        return None

    def visit_recap(self, cell: cells.RecapCell) -> None:
        return None

    def visit_character(self, cell: cells.CharacterCell) -> None:
        return None

    def visit_place(self, cell: cells.PlaceCell) -> None:
        return None

    def visit_unknown(self, cell: cells.UnknownCell) -> None:
        return None
