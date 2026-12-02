import unittest

from parameterized import parameterized

from authordoc.passages_synchronizer import with_synchronized_passages
from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.iterators.story_words_iterator import StoryWordsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cell import Cell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange


class DocumentWithCells(unittest.TestCase):
    def setUp(self) -> None:
        # The story: "She saw the door." in c2, "He heard the bell." in c3.
        # The concept points at "the bell." in c3, the event at all of c3.
        self.document = Document.from_cells(
            [
                MarkdownCell("She saw the door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                SalientConceptCell(
                    "Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"
                ),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
            ]
        )

    @parameterized.expand(
        [
            (
                "a_cell_added",
                [
                    MarkdownCell("She saw the door.", False, "c2"),
                    MarkdownCell("It rang.", False, "c4"),
                    MarkdownCell("He heard the bell.", False, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
                "She saw the door. It rang. He heard the bell.",
            ),
            (
                "a_cell_removed",
                [
                    MarkdownCell("He heard the bell.", False, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
                "He heard the bell.",
            ),
            (
                "the_cells_reordered",
                [
                    MarkdownCell("He heard the bell.", False, "c3"),
                    MarkdownCell("She saw the door.", False, "c2"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
                "He heard the bell. She saw the door.",
            ),
        ]
    )
    def test_the_story_is_told_in_the_order_of_the_cells(
        self, _, cells: list[Cell], expected_story: str
    ) -> None:
        self.document.set_cells(cells)

        story_words = StoryWordsIterator(self.document)
        words = [word.text for word in story_words]
        story = " ".join(words)
        self.assertEqual(story, expected_story)

    @parameterized.expand(
        [
            (
                "a_cell_is_added",
                [
                    MarkdownCell("She saw the door.", False, "c2"),
                    MarkdownCell("It rang.", False, "c4"),
                    MarkdownCell("He heard the bell.", False, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
            ),
            (
                "a_cell_before_them_is_removed",
                [
                    MarkdownCell("He heard the bell.", False, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
            ),
            (
                "the_cells_are_reordered",
                [
                    MarkdownCell("He heard the bell.", False, "c3"),
                    MarkdownCell("She saw the door.", False, "c2"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                ],
            ),
        ]
    )
    def test_passages_and_events_keep_their_words_when(self, _, cells: list[Cell]) -> None:
        new_document = self.document.clone()
        new_document.set_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the bell.")
        assert event.story_word_range is not None
        self.assertEqual(story_words.text(event.story_word_range), "He heard the bell.")

    def test_passages_and_events_lose_the_words_of_a_removed_cell(self) -> None:
        new_document = self.document.clone()
        new_document.set_cells(
            [
                MarkdownCell("She saw the door.", False, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
            ]
        )
        changed = with_synchronized_passages(self.document, new_document)

        (concept,) = SalientConceptsIterator(changed)
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(concept.references, ())
        self.assertIsNone(event.story_word_range)

    def test_a_cell_added_points_at_the_words_it_sets(self) -> None:
        new_document = self.document.clone()
        new_document.set_cells(
            [
                MarkdownCell("She saw the door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1"),
                SalientConceptCell("Door", [SalientConceptReference("r2", StoryWordRange("c2", 8, 17))], "What she saw.", False, "k2"),
            ]
        )
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (_, door) = SalientConceptsIterator(changed)
        (reference,) = door.references
        self.assertEqual(story_words.text(reference.story_word_range), "the door.")
