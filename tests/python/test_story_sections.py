import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.story_sections import (
    move_the_section_down,
    move_the_section_up,
    remove_the_section,
    stands_outside_the_story,
)
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange


SHE_SAW = MarkdownCell("She saw the door.", False, "c2")
HE_HEARD = MarkdownCell("He heard the bell.", False, "c3")
THE_BELL = SalientConceptCell(
    "Bell", (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),), "What he heard.", False, "k1"
)
THE_PLOT = PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1")


class ChangingASection(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                ChapterCell("One", "", False, "ch1"),
                SHE_SAW,
                ChapterCell("Two", "", False, "ch2"),
                HE_HEARD,
                THE_BELL,
                THE_PLOT,
            ]
        )

    @parameterized.expand(
        [
            (
                "moved_up_takes_its_passages_and_events_with_it",
                move_the_section_up,
                "ch2",
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
                StoryWordRange("c3", 0, 18),
            ),
            (
                "moved_down_leaves_the_passages_and_events_after_it",
                move_the_section_down,
                "ch1",
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
                StoryWordRange("c3", 0, 18),
            ),
            (
                "removed_leaves_the_passages_and_events_after_it",
                remove_the_section,
                "ch1",
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
                StoryWordRange("c3", 0, 18),
            ),
            (
                "removed_loses_the_passages_and_events_in_it",
                remove_the_section,
                "ch2",
                (),
                None,
            ),
        ]
    )
    def test_keeps_passages_and_events_on_their_words(
        self,
        _,
        change: Callable[[Document, str], Document],
        cell_id: str,
        expected_references: tuple[SalientConceptReference, ...],
        expected_words: StoryWordRange | None,
    ) -> None:
        changed = change(self.document, cell_id)

        (concept,) = SalientConceptsIterator(changed)
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(concept.references, expected_references)
        self.assertEqual(event.story_word_range, expected_words)


class StandingOutsideTheStory(unittest.TestCase):
    @parameterized.expand(
        [
            ("a_character", "character", True),
            ("a_place", "place", True),
            ("a_salient_concept", "salient-concept", True),
            ("a_plot", "plot", True),
            ("a_chapter", "chapter", False),
            ("a_markdown_cell", "markdown", False),
        ]
    )
    def test_is_said_of_the_kinds_that_tell_no_story(
        self, _, kind: str, expected: bool
    ) -> None:
        stands_outside = stands_outside_the_story(kind)

        self.assertEqual(stands_outside, expected)
