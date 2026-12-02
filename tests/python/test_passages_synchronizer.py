import unittest

from parameterized import parameterized

from authordoc.storydoc.cells.plot_cell import PlotEdge, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import SalientConceptReference
from authordoc.storydoc.cells.story_word_range import StoryWordRange
from authordoc.storydoc.storydoc import Document
from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.passages_synchronizer import synchronize_passages

THE_CHAPTER = '<!-- cell: chapter title="One" id="c1" -->\n'
THE_NOTE = '<!-- cell: note id="n1" -->\n\n<!--\nNot a story word.\n-->\n'
HE_HEARD = '<!-- cell: markdown id="c3" -->\n\nHe heard the bell.\n'
IT_RANG = '<!-- cell: markdown id="c4" -->\n\nIt rang.\n'


def she_saw(door: str) -> str:
    return f'<!-- cell: markdown id="c2" -->\n\n{door}\n'


def the_concept(words: str) -> str:
    return f'<!-- cell: salient-concept title="Door" words="{words}" id="k1" -->\n\nWhat she saw.\n'


def the_plot(nodes: str, edges: str) -> str:
    return f'<!-- cell: plot title="The bell" nodes="{nodes}" edges="{edges}" id="p1" -->\n\nHe hears the bell.\n'


class SalientConceptPassages(unittest.TestCase):
    @parameterized.expand(
        [
            # As the author writes in a cell.
            (
                "stay_when_a_word_is_written_in_a_cell_before_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c3:9-18")],
                [she_saw("She saw the old door."), HE_HEARD, the_concept("r1:c3:9-18")],
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
            ),
            (
                "take_in_a_word_written_among_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:4-17")],
                [she_saw("She saw the old door."), HE_HEARD, the_concept("r1:c2:4-17")],
                (SalientConceptReference("r1", StoryWordRange("c2", 4, 21)),),
            ),
            (
                "leave_out_a_word_written_just_before_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:8-17")],
                [she_saw("She saw quietly the door."), HE_HEARD, the_concept("r1:c2:8-17")],
                (SalientConceptReference("r1", StoryWordRange("c2", 16, 25)),),
            ),
            (
                "leave_out_a_word_written_just_after_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:4-11")],
                [she_saw("She saw the old door."), HE_HEARD, the_concept("r1:c2:4-11")],
                (SalientConceptReference("r1", StoryWordRange("c2", 4, 11)),),
            ),
            (
                "keep_a_word_of_theirs_that_was_written_over",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:4-17")],
                [she_saw("She sees the door."), HE_HEARD, the_concept("r1:c2:4-17")],
                (SalientConceptReference("r1", StoryWordRange("c2", 4, 18)),),
            ),
            (
                "lose_a_passage_whose_words_were_all_deleted",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:4-7, r2:c2:8-17")],
                [she_saw("She saw"), HE_HEARD, the_concept("r1:c2:4-7, r2:c2:8-17")],
                (SalientConceptReference("r1", StoryWordRange("c2", 4, 7)),),
            ),
            (
                "are_gone_when_every_one_of_them_was_deleted",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:8-17")],
                [she_saw("She saw"), HE_HEARD, the_concept("r1:c2:8-17")],
                (),
            ),
            (
                "stay_with_cells_that_are_not_prose_around_them",
                [THE_CHAPTER, she_saw("She saw the door."), THE_NOTE, HE_HEARD, the_concept("r1:c3:9-18")],
                [THE_CHAPTER, she_saw("She saw the old door."), THE_NOTE, HE_HEARD, the_concept("r1:c3:9-18")],
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
            ),
            # As the author adds, takes out and moves cells.
            (
                "stay_when_a_cell_is_written_before_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c3:9-18")],
                [she_saw("She saw the door."), IT_RANG, HE_HEARD, the_concept("r1:c3:9-18")],
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
            ),
            (
                "stay_when_a_cell_before_them_is_taken_out",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c3:9-18")],
                [HE_HEARD, the_concept("r1:c3:9-18")],
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
            ),
            (
                "go_with_the_cell_they_stand_in_when_it_moves",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c3:9-18")],
                [HE_HEARD, she_saw("She saw the door."), the_concept("r1:c3:9-18")],
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
            ),
            (
                "are_gone_with_the_cell_they_stand_in",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:8-17, r2:c3:9-18")],
                [HE_HEARD, the_concept("r1:c2:8-17, r2:c3:9-18")],
                (SalientConceptReference("r2", StoryWordRange("c3", 9, 18)),),
            ),
            # That the change writes itself.
            (
                "are_left_as_the_change_writes_them",
                [she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:8-17")],
                [she_saw("She saw the old door."), HE_HEARD, the_concept("r1:c2:12-21")],
                (SalientConceptReference("r1", StoryWordRange("c2", 12, 21)),),
            ),
            (
                "are_left_as_they_come_when_the_concept_is_added",
                [she_saw("She saw the door."), HE_HEARD],
                [she_saw("She saw the old door."), HE_HEARD, the_concept("r1:c2:12-21")],
                (SalientConceptReference("r1", StoryWordRange("c2", 12, 21)),),
            ),
        ]
    )
    def test_keep_to_the_words_they_point_at(
        self, _, cells_before: list[str], cells_after: list[str], expected: tuple[SalientConceptReference, ...]
    ) -> None:
        before_text = "\n".join(cells_before)
        after_text = "\n".join(cells_after)
        before = Document.deserialize(before_text)
        after = Document.deserialize(after_text)

        passages_moved = synchronize_passages(before, after)

        story = passages_moved.apply(after)
        (concept,) = SalientConceptsIterator(story)
        self.assertEqual(concept.references, expected)


class PlotNodes(unittest.TestCase):
    @parameterized.expand(
        [
            (
                "move_on_when_a_word_is_written_before_them",
                [she_saw("She saw the door."), HE_HEARD, the_plot("n-she:c2:0-3, n-door:c2:12-17", "e-1:n-she>n-door")],
                [she_saw("She saw the old door."), HE_HEARD, the_plot("n-she:c2:0-3, n-door:c2:12-17", "e-1:n-she>n-door")],
                (PlotNode("n-she", StoryWordRange("c2", 0, 3)), PlotNode("n-door", StoryWordRange("c2", 16, 21))),
                (PlotEdge("e-1", "n-she", "n-door"),),
            ),
            (
                "stay_in_the_plot_with_their_edges_told_by_no_words_when_all_their_words_are_deleted",
                [
                    she_saw("She saw the door."),
                    HE_HEARD,
                    the_plot("n-she:c2:0-3, n-door:c2:8-17, n-bell:c3:9-18", "e-1:n-she>n-door, e-2:n-she>n-bell"),
                ],
                [
                    she_saw("She saw"),
                    HE_HEARD,
                    the_plot("n-she:c2:0-3, n-door:c2:8-17, n-bell:c3:9-18", "e-1:n-she>n-door, e-2:n-she>n-bell"),
                ],
                (
                    PlotNode("n-she", StoryWordRange("c2", 0, 3)),
                    PlotNode("n-door", None),
                    PlotNode("n-bell", StoryWordRange("c3", 9, 18)),
                ),
                (PlotEdge("e-1", "n-she", "n-door"), PlotEdge("e-2", "n-she", "n-bell")),
            ),
        ]
    )
    def test_keep_to_the_words_that_tell_them(
        self,
        _,
        cells_before: list[str],
        cells_after: list[str],
        expected_nodes: tuple[PlotNode, ...],
        expected_edges: tuple[PlotEdge, ...],
    ) -> None:
        before_text = "\n".join(cells_before)
        after_text = "\n".join(cells_after)
        before = Document.deserialize(before_text)
        after = Document.deserialize(after_text)

        passages_moved = synchronize_passages(before, after)

        story = passages_moved.apply(after)
        (plot,) = PlotsIterator(story)
        self.assertEqual(plot.nodes, expected_nodes)
        self.assertEqual(plot.edges, expected_edges)


class AChangeThatMovesNoPassage(unittest.TestCase):
    def test_asks_for_no_change_of_its_own(self) -> None:
        before_text = "\n".join([she_saw("She saw the door."), HE_HEARD, the_concept("r1:c2:8-17")])
        after_text = "\n".join(
            [
                she_saw("She saw the door."),
                '<!-- cell: markdown id="c3" -->\n\nHe heard the bells.\n',
                the_concept("r1:c2:8-17"),
            ]
        )
        before = Document.deserialize(before_text)
        after = Document.deserialize(after_text)

        passages_moved = synchronize_passages(before, after)

        self.assertTrue(passages_moved.is_empty())


class SuggestionOfASalientConcept(unittest.TestCase):
    def test_stays_on_when_the_passages_of_the_concept_are_moved(self) -> None:
        old_document = Document.deserialize(
            '<!-- cell: markdown id="c2" -->\n\nShe saw the door.\n\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:c2:12-16" -->\n'
        )
        new_document = Document.deserialize(
            '<!-- cell: markdown id="c2" -->\n\nAt last she saw the door.\n\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:c2:12-16" -->\n'
        )
        concept = new_document.cell_with_id("k1")
        assert concept is not None
        concept.start_suggestion()
        passages_moved_diff = synchronize_passages(old_document, new_document)

        synchronized_document = passages_moved_diff.apply(new_document)

        (synchronized_concept,) = SalientConceptsIterator(synchronized_document)
        expected_range = StoryWordRange("c2", 20, 24)
        expected_reference = SalientConceptReference("r1", expected_range)
        self.assertEqual(
            [synchronized_concept.has_suggestion(), synchronized_concept.references],
            [True, (expected_reference,)],
        )
