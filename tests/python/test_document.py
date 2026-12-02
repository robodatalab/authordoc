import unittest
from pathlib import Path

from parameterized import parameterized

from authordoc.passages_synchronizer import with_synchronized_passages
from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cell import Cell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange
from authordoc.storydoc.cells.unknown_cell import UnknownCell


SHE_SAW = MarkdownCell("She saw the door.", False, "c2")
HE_HEARD = MarkdownCell("He heard the bell.", False, "c3")
THE_BELL = SalientConceptCell(
    "Bell", (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),), "What he heard.", False, "k1"
)
THE_PLOT = PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1")


class ReplacingACell(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                MarkdownCell("The lantern had gone out.", False, "m1"),
                MarkdownCell("The door stood open.", False, "m2"),
            ]
        )

    def test_puts_the_cell_in_the_place_of_the_one_with_its_id(self) -> None:
        lit = MarkdownCell("The lantern was lit.", False, "m1")

        self.document.set_cell(lit)

        self.assertEqual(
            [cell.serialize() for cell in self.document.cells],
            [
                '<!-- cell: markdown id="m1" -->\n\nThe lantern was lit.',
                '<!-- cell: markdown id="m2" -->\n\nThe door stood open.',
            ],
        )
        self.assertIn("The lantern was lit.", self.document.text)

    def test_leaves_a_clone_taken_before_as_it_was(self) -> None:
        cloned_document = self.document.clone()
        text_before = self.document.serialize()
        lit = MarkdownCell("The lantern was lit.", False, "m1")

        self.document.set_cell(lit)

        self.assertEqual(cloned_document.serialize(), text_before)

    def test_changes_nothing_when_no_cell_has_the_id(self) -> None:
        cells_before = self.document.cells
        bell = MarkdownCell("A bell rang.", False, "m3")

        self.document.set_cell(bell)

        self.assertEqual(self.document.cells, cells_before)


class ChangingADocument(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells([SHE_SAW, HE_HEARD, THE_BELL, THE_PLOT])

    @parameterized.expand(
        [
            (
                "a_word_written_in_a_cell_before_them_leaves_them",
                MarkdownCell("She saw the old door.", False, "c2"),
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
                StoryWordRange("c3", 0, 18),
            ),
            (
                "a_word_of_theirs_written_over_keeps_them",
                MarkdownCell("He heard the bells.", False, "c3"),
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 19)),),
                StoryWordRange("c3", 0, 19),
            ),
            (
                "the_words_they_point_at_deleted_lose_them",
                MarkdownCell("He heard", False, "c3"),
                (),
                StoryWordRange("c3", 0, 8),
            ),
        ]
    )
    def test_with_a_cell_keeps_passages_and_events_on_their_words(
        self, _, cell: MarkdownCell, expected_references: tuple[SalientConceptReference, ...], expected_words: StoryWordRange
    ) -> None:
        new_document = self.document.clone()
        new_document.set_cell(cell)
        changed = with_synchronized_passages(self.document, new_document)

        (concept,) = SalientConceptsIterator(changed)
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(concept.references, expected_references)
        self.assertEqual(event.story_word_range, expected_words)

    def test_its_cells_are_a_copy_that_changes_no_document(self) -> None:
        cells = self.document.cells

        cells.clear()

        self.assertEqual(self.document.cells, [SHE_SAW, HE_HEARD, THE_BELL, THE_PLOT])

    def test_its_cells_cannot_be_set(self) -> None:
        with self.assertRaises(AttributeError):
            self.document.cells = []  # type: ignore[misc]

    def test_its_path_cannot_be_set(self) -> None:
        with self.assertRaises(AttributeError):
            self.document.path = Path("elsewhere.author")  # type: ignore[misc]


class GettingACell(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                MarkdownCell("The lantern had gone out.", False, "m1"),
                UnknownCell("epigraph", {}, "A line.", False, "e1"),
                UnknownCell("epigraph", {}, "Another line.", False, "e2"),
            ]
        )

    @parameterized.expand(
        [
            (
                "a_cell_of_a_known_type",
                MarkdownCell,
                "markdown",
                MarkdownCell("The lantern had gone out.", False, "m1"),
            ),
            (
                "the_first_of_two_cells_of_the_kind",
                UnknownCell,
                "epigraph",
                UnknownCell("epigraph", {}, "A line.", False, "e1"),
            ),
            (
                "none_when_no_cell_has_the_kind",
                UnknownCell,
                "dedication",
                None,
            ),
            (
                "none_when_the_cell_of_the_kind_is_of_another_type",
                UnknownCell,
                "markdown",
                None,
            ),
        ]
    )
    def test_gives_the_first_cell_of_the_type_with_the_kind(
        self,
        _,
        cell_type: type[Cell],
        kind: str,
        expected: Cell | None,
    ) -> None:
        found = self.document.get_cell(cell_type, kind)

        self.assertEqual(found, expected)
