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
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("He heard the bell.", False, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("He heard the bell.", False, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
            (
                MarkdownCell("She saw the old door.", False, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, "k1"),
                MarkdownCell("She saw the old door.", False, "c2"),
                MarkdownCell("He heard the bell.", False, "c3"),
            ),
        ]
    )
    def test_content_is_invariant_under_different_ordering_of_the_cells_when_a_new_event_is_set_against_new_prose(self, *cells: Cell) -> None:
        new_document = self.document.clone()
        new_document.set_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (bell, door) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the bell.")
        assert bell.story_word_range is not None
        self.assertEqual(story_words.text(bell.story_word_range), "He heard the bell.")
        assert door.story_word_range is not None
        self.assertEqual(story_words.text(door.story_word_range), "the old door.")
