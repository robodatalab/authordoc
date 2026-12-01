from __future__ import annotations

from authordoc.storydoc import cell_visitor
from authordoc.storydoc import cells

# What an attribute says when the answer to it is no.
NO = "no"

FULL_PAGE = "full-page"

UNIQUE_ID = "id"
FOLDED = "folded"
TRUE = "true"

TITLE = "title"
SUBTITLE = "subtitle"
AUTHOR = "author"
PUBLISHER = "publisher"
DATE = "date"
VERSION = "version"
ISBN = "isbn"
COVER_DESIGNER = "cover-designer"
LANGUAGE = "language"
SRC = "src"
KDP = "kdp"
WEBSITE = "website"
SUBSTACK = "substack"
PORTRAIT = "portrait"
DOCUMENTS = "documents"

SALIENT_CONCEPT_REFERENCES = "words"

PLOT_NODES = "nodes"
PLOT_EDGES = "edges"
PLOT_CONCEPTS = "concepts"
PLOT_CHARACTERS = "characters"

CHARACTER_CONCEPTS = "concepts"

PLACE_PARENT = "parent"


def _without_the_ones_nothing_is_said_about(
    attributes: dict[str, str],
) -> dict[str, str]:
    return {name: value for name, value in attributes.items() if value != ""}


def _written_salient_concept_references(
    references: list[cells.SalientConceptReference],
) -> str:
    return ", ".join(
        f"{reference.reference_id}:{reference.story_word_range.cell_id}"
        f":{reference.story_word_range.start}-{reference.story_word_range.end}"
        for reference in references
    )


def _written_plot_edges(edges: list[cells.PlotEdge]) -> str:
    return ", ".join(
        f"{edge.edge_id}:{edge.from_node_id}>{edge.to_node_id}" for edge in edges
    )


def _written_cell_ids(cell_ids: list[str]) -> str:
    written = ", ".join(cell_ids)
    return written


class MarkerAttributes(cell_visitor.CellVisitor[dict[str, str]]):
    def visit_markdown(self, cell: cells.MarkdownCell) -> dict[str, str]:
        return {}

    def visit_chapter(self, cell: cells.ChapterCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about({TITLE: cell.title})

    def visit_part(self, cell: cells.PartCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about({TITLE: cell.title})

    def visit_divider(self, cell: cells.DividerCell) -> dict[str, str]:
        return {}

    def visit_title_page(self, cell: cells.TitlePageCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about(
            {
                TITLE: cell.title,
                SUBTITLE: cell.subtitle,
                AUTHOR: cell.author,
                PUBLISHER: cell.publisher,
                DATE: cell.date,
                VERSION: cell.version,
                ISBN: cell.isbn,
                COVER_DESIGNER: cell.cover_designer,
                LANGUAGE: cell.language,
            }
        )

    def visit_image(self, cell: cells.ImageCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about(
            {SRC: cell.src, FULL_PAGE: "" if cell.full_page else NO}
        )

    def visit_table_of_contents(self, cell: cells.TableOfContentsCell) -> dict[str, str]:
        return {}

    def visit_disclaimer(self, cell: cells.DisclaimerCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about({TITLE: cell.title})

    def visit_about(self, cell: cells.AboutCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about(
            {
                KDP: cell.kdp,
                WEBSITE: cell.website,
                SUBSTACK: cell.substack,
                PORTRAIT: cell.portrait,
            }
        )

    def visit_blurb(self, cell: cells.BlurbCell) -> dict[str, str]:
        return {}

    def visit_note(self, cell: cells.NoteCell) -> dict[str, str]:
        return {}

    def visit_recap(self, cell: cells.RecapCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about({DOCUMENTS: cell.documents})

    def visit_salient_concept(self, cell: cells.SalientConceptCell) -> dict[str, str]:
        references = _written_salient_concept_references(cell.references)
        return _without_the_ones_nothing_is_said_about(
            {TITLE: cell.title, SALIENT_CONCEPT_REFERENCES: references}
        )

    # A plot's events are its body; its marker says only its title, its edges,
    # the concepts it references and the characters it follows.
    def visit_plot(self, cell: cells.PlotCell) -> dict[str, str]:
        edges = _written_plot_edges(cell.edges)
        concepts = _written_cell_ids(cell._concepts)
        characters = _written_cell_ids(cell._characters)
        return _without_the_ones_nothing_is_said_about(
            {
                TITLE: cell.title,
                PLOT_EDGES: edges,
                PLOT_CONCEPTS: concepts,
                PLOT_CHARACTERS: characters,
            }
        )

    def visit_character(self, cell: cells.CharacterCell) -> dict[str, str]:
        concepts = _written_cell_ids(cell._concepts)
        return _without_the_ones_nothing_is_said_about(
            {TITLE: cell.title, CHARACTER_CONCEPTS: concepts}
        )

    def visit_place(self, cell: cells.PlaceCell) -> dict[str, str]:
        return _without_the_ones_nothing_is_said_about(
            {TITLE: cell.title, PLACE_PARENT: cell._parent}
        )

    def visit_unknown(self, cell: cells.UnknownCell) -> dict[str, str]:
        return dict(cell.attrs)
