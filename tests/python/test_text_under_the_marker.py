import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser

EVERY_KIND_OF_CELL_WITH_TEXT = [
    (
        "about",
        lambda: cells.AboutCell("", "", "", "", "Old text.", False, "a1"),
        lambda named_cell: named_cell.authors_bio,
        lambda named_cell, text: named_cell.set_authors_bio(text),
    ),
    (
        "blurb",
        lambda: cells.BlurbCell("Old text.", False, "b1"),
        lambda named_cell: named_cell.blurb_text,
        lambda named_cell, text: named_cell.set_blurb_text(text),
    ),
    (
        "chapter",
        lambda: cells.ChapterCell("Bell", "Old text.", False, "h1"),
        lambda named_cell: named_cell.chapter_text,
        lambda named_cell, text: named_cell.set_chapter_text(text),
    ),
    (
        "character",
        lambda: cells.CharacterCell("Captain Varn", "Old text.", False, "v1"),
        lambda named_cell: named_cell.backstory,
        lambda named_cell, text: named_cell.set_backstory(text),
    ),
    (
        "disclaimer",
        lambda: cells.DisclaimerCell("Disclaimer", "Old text.", False, "d1"),
        lambda named_cell: named_cell.disclaimer_text,
        lambda named_cell, text: named_cell.set_disclaimer_text(text),
    ),
    (
        "divider",
        lambda: cells.DividerCell("Old text.", False, "x1"),
        lambda named_cell: named_cell.divider_text,
        lambda named_cell, text: named_cell.set_divider_text(text),
    ),
    (
        "image",
        lambda: cells.ImageCell("art/cover.jpg", True, "Old text.", False, "i1"),
        lambda named_cell: named_cell.image_text,
        lambda named_cell, text: named_cell.set_image_text(text),
    ),
    (
        "markdown",
        lambda: cells.MarkdownCell("Old text.", False, "c1"),
        lambda named_cell: named_cell.markdown_text,
        lambda named_cell, text: named_cell.set_markdown_text(text),
    ),
    (
        "note",
        lambda: cells.NoteCell("Old text.", False, "n1"),
        lambda named_cell: named_cell.note_text,
        lambda named_cell, text: named_cell.set_note_text(text),
    ),
    (
        "part",
        lambda: cells.PartCell("Book One", "Old text.", False, "p1"),
        lambda named_cell: named_cell.part_text,
        lambda named_cell, text: named_cell.set_part_text(text),
    ),
    (
        "place",
        lambda: cells.PlaceCell("Hollowmere village", "Old text.", False, "hv"),
        lambda named_cell: named_cell.description,
        lambda named_cell, text: named_cell.set_description(text),
    ),
    (
        "recap",
        lambda: cells.RecapCell("one.author", "Old text.", False, "r1"),
        lambda named_cell: named_cell.recap_text,
        lambda named_cell, text: named_cell.set_recap_text(text),
    ),
    (
        "salient_concept",
        lambda: cells.SalientConceptCell("Bell", [], "Old text.", False, "k1"),
        lambda named_cell: named_cell.description,
        lambda named_cell, text: named_cell.set_description(text),
    ),
    (
        "table_of_contents",
        lambda: cells.TableOfContentsCell("Old text.", False, "t1"),
        lambda named_cell: named_cell.table_of_contents_text,
        lambda named_cell, text: named_cell.set_table_of_contents_text(text),
    ),
    (
        "title_page",
        lambda: cells.TitlePageCell("The Door", "", "", "", "", "", "", "", "", "Old text.", False, "tp1"),
        lambda named_cell: named_cell.title_page_text,
        lambda named_cell, text: named_cell.set_title_page_text(text),
    ),
    (
        "unknown",
        lambda: cells.UnknownCell("epigraph", {}, "Old text.", False, "u1"),
        lambda named_cell: named_cell.body_text,
        lambda named_cell, text: named_cell.set_body_text(text),
    ),
]


class TextUnderTheMarkerOfACell(unittest.TestCase):
    @parameterized.expand(EVERY_KIND_OF_CELL_WITH_TEXT)
    def test_is_read_by_its_name(
        self,
        _,
        new_cell: Callable[[], cell.Cell],
        get_text: Callable[[cell.Cell], str],
        set_text: Callable[[cell.Cell, str], None],
    ) -> None:
        named_cell = new_cell()

        text = get_text(named_cell)

        self.assertEqual(text, "Old text.")

    @parameterized.expand(EVERY_KIND_OF_CELL_WITH_TEXT)
    def test_is_written_under_the_marker_once_set_by_its_name(
        self,
        _,
        new_cell: Callable[[], cell.Cell],
        get_text: Callable[[cell.Cell], str],
        set_text: Callable[[cell.Cell, str], None],
    ) -> None:
        named_cell = new_cell()

        set_text(named_cell, "New text.")

        text = get_text(named_cell)
        cell_text = named_cell.serialize()
        text_under_marker = parser.deserialize_source(cell_text)
        self.assertEqual([text, text_under_marker], ["New text.", "New text."])
