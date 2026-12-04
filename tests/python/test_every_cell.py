import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc

EVERY_KIND_OF_CELL = [
    ("about", lambda: cells.AboutCell("kdp.example", "site.example", "sub.example", "me.jpg", "About me.", False, "a1")),
    ("blurb", lambda: cells.BlurbCell("A door opens.", False, "b1")),
    ("chapter", lambda: cells.ChapterCell("Bell", "The bell rings.", False, "h1")),
    ("character", lambda: cells.CharacterCell("Captain Varn", "She left the fleet.", False, "v1", ["k1"])),
    ("disclaimer", lambda: cells.DisclaimerCell("Disclaimer", "All invented.", False, "d1")),
    ("divider", lambda: cells.DividerCell("", False, "x1")),
    ("image", lambda: cells.ImageCell("art/cover.jpg", False, "The cover.", False, "i1")),
    ("markdown", lambda: cells.MarkdownCell("She saw the door.", False, "c1")),
    ("note", lambda: cells.NoteCell("Check the dates.", False, "n1")),
    ("part", lambda: cells.PartCell("Book One", "", False, "p1")),
    ("place", lambda: cells.PlaceCell("Hollowmere village", "A village of weavers.", False, "hv", "en")),
    (
        "plot",
        lambda: cells.PlotCell(
            "The door",
            [cells.PlotNode("e1", cells.StoryWordRange("c1", 0, 17), "1.1", "hv", ["v1"], "She sees it.")],
            [cells.PlotEdge("x1", "e1", "e1")],
            "She finds the door.",
            False,
            "pl1",
            ["k1"],
            ["v1"],
        ),
    ),
    ("recap", lambda: cells.RecapCell("one.author", "Before this.", False, "r1")),
    (
        "salient_concept",
        lambda: cells.SalientConceptCell(
            "Bell",
            [cells.SalientConceptReference("r1", cells.StoryWordRange("c1", 8, 17))],
            "What she saw.",
            False,
            "k1",
        ),
    ),
    ("table_of_contents", lambda: cells.TableOfContentsCell("", False, "t1")),
    (
        "title_page",
        lambda: cells.TitlePageCell(
            "The Door", "A story", "A. Writer", "Press", "2026", "1", "123", "B. Painter", "en", "", False, "tp1"
        ),
    ),
    ("unknown", lambda: cells.UnknownCell("epigraph", {"by": "Anon"}, "A line.", False, "u1")),
]


class EveryKindOfCell(unittest.TestCase):
    @parameterized.expand(EVERY_KIND_OF_CELL)
    def test_clones_to_another_cell_written_as_it_is(self, _, new_cell: Callable[[], cell.Cell]) -> None:
        original_cell = new_cell()

        cloned_cell = original_cell.clone()

        self.assertIsNot(cloned_cell, original_cell)
        self.assertEqual([type(cloned_cell), cloned_cell.serialize()], [type(original_cell), original_cell.serialize()])

    @parameterized.expand(EVERY_KIND_OF_CELL)
    def test_is_folded_once_set_folded(self, _, new_cell: Callable[[], cell.Cell]) -> None:
        folded_cell = new_cell()

        folded_cell.set_folded(True)

        self.assertEqual([folded_cell.get_folded(), 'folded="true"' in folded_cell.serialize()], [True, True])

    @parameterized.expand(EVERY_KIND_OF_CELL)
    def test_leaves_its_clone_unfolded_when_folded(self, _, new_cell: Callable[[], cell.Cell]) -> None:
        folded_cell = new_cell()
        cloned_cell = folded_cell.clone()

        folded_cell.set_folded(True)

        self.assertFalse(cloned_cell.get_folded())

    @parameterized.expand(EVERY_KIND_OF_CELL)
    def test_is_read_by_a_document_as_its_own_kind_of_cell(self, _, new_cell: Callable[[], cell.Cell]) -> None:
        written_cell = new_cell()
        text = written_cell.serialize()

        document = storydoc.Document.deserialize(text)

        (read_cell,) = document.cells
        self.assertEqual([type(read_cell), read_cell.serialize()], [type(written_cell), text])

    @parameterized.expand(
        [
            ("about", cells.AboutCell, '<!-- cell: markdown id="c1" -->'),
            ("blurb", cells.BlurbCell, '<!-- cell: markdown id="c1" -->'),
            ("chapter", cells.ChapterCell, '<!-- cell: markdown id="c1" -->'),
            ("character", cells.CharacterCell, '<!-- cell: markdown id="c1" -->'),
            ("disclaimer", cells.DisclaimerCell, '<!-- cell: markdown id="c1" -->'),
            ("divider", cells.DividerCell, '<!-- cell: markdown id="c1" -->'),
            ("image", cells.ImageCell, '<!-- cell: markdown id="c1" -->'),
            ("markdown", cells.MarkdownCell, '<!-- cell: note id="c1" -->'),
            ("note", cells.NoteCell, '<!-- cell: markdown id="c1" -->'),
            ("part", cells.PartCell, '<!-- cell: markdown id="c1" -->'),
            ("place", cells.PlaceCell, '<!-- cell: markdown id="c1" -->'),
            ("plot", cells.PlotCell, '<!-- cell: markdown id="c1" -->'),
            ("recap", cells.RecapCell, '<!-- cell: markdown id="c1" -->'),
            ("salient_concept", cells.SalientConceptCell, '<!-- cell: markdown id="c1" -->'),
            ("table_of_contents", cells.TableOfContentsCell, '<!-- cell: markdown id="c1" -->'),
            ("title_page", cells.TitlePageCell, '<!-- cell: markdown id="c1" -->'),
            ("unknown", cells.UnknownCell, '<!-- cell: markdown id="c1" -->'),
        ]
    )
    def test_is_not_read_from_the_text_of_another_kind_of_cell(self, _, cell_type: type[cell.Cell], text: str) -> None:
        with self.assertRaises(ValueError):
            cell_type.deserialize(text)
