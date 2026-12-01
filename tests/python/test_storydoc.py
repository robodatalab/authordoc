import json
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

from parameterized import parameterized

from authordoc.storydoc import storydoc
from authordoc.diff import AuthorDocDiff
from authordoc.parser import parse, parse_suggestions
from authordoc.passages_synchronizer import with_synchronized_passages
from authordoc.iterators.chapters_iterator import ChaptersIterator
from authordoc.iterators.breadth_first_places_iterator import BreadthFirstPlacesIterator
from authordoc.iterators.depth_first_places_iterator import DepthFirstPlacesIterator
from authordoc.iterators.prose_cells_iterator import ProseCellsIterator
from authordoc.iterators.plots_iterator import PlotsIterator, get_plot_of_edge, get_plot_of_node
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.iterators.top_level_places_iterator import TopLevelPlacesIterator
from authordoc.iterators.story_lines_iterator import StoryLinesIterator
from authordoc.iterators.story_words_iterator import StoryWordsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.story_sections import (
    move_the_section_down,
    move_the_section_up,
    remove_the_section,
    stands_outside_the_story,
)
from authordoc.storydoc.cells.blurb_cell import BlurbCell
from authordoc.storydoc.cell import Cell
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.character_cell import CharacterCell
from authordoc.storydoc.cells.divider_cell import DIVIDER, DividerCell
from authordoc.storydoc.cells.image_cell import ImageCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.note_cell import NoteCell
from authordoc.storydoc.cells.part_cell import PartCell
from authordoc.storydoc.cells.place_cell import PlaceCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotEdge, PlotNode
from authordoc.storydoc.cells.recap_cell import RecapCell
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange
from authordoc.storydoc.cells.table_of_contents_cell import TableOfContentsCell
from authordoc.storydoc.cells.title_page_cell import TitlePageCell
from authordoc.storydoc.cells.unknown_cell import UnknownCell

CORPUS = json.loads(
    (Path(__file__).parents[1] / "storydoc_corpus.json").read_text(encoding="utf-8")
)


class StoryLines(unittest.TestCase):
    def build_document(self) -> Document:
        return Document.from_cells(
                [
                    TitlePageCell("Veriona"),
                    ChapterCell("The First Night"),
                    MarkdownCell(
                        "The lantern had gone out.\n"
                        "<!-- ask Mara whether this is the third time -->\n"
                        "She did not light it."
                    ),
                    NoteCell("Remember the lantern."),
                    BlurbCell("A woman loses her name."),
                    RecapCell("", "What happened before."),
                    TableOfContentsCell("1. The First Night"),
                    MarkdownCell("The door stood open."),
                ]
            )

    def test_are_the_prose_of_the_markdown_cells_and_nothing_else(self) -> None:
        said = [line for _, line in StoryLinesIterator(self.build_document())]

        self.assertEqual(
            said,
            [
                "The lantern had gone out.",
                "She did not light it.",
                "The door stood open.",
            ],
        )

    def test_say_which_line_of_the_document_each_is_written_on(self) -> None:
        document = self.build_document()

        for index, said in StoryLinesIterator(document):
            self.assertEqual(document.lines[index], said)

    def test_can_be_asked_for_one_stretch_of_the_document(self) -> None:
        document = self.build_document()
        lantern = document.cells[2]
        assert lantern.at is not None

        self.assertEqual(
            [line for _, line in StoryLinesIterator(document, *lantern.at)],
            ["The lantern had gone out.", "She did not light it."],
        )


class Corpus(unittest.TestCase):
    def test_every_document_reads_as_the_corpus_says(self) -> None:
        # The same file drives the TypeScript tests, so a rule added in one
        # language cannot quietly go unimplemented in the other.
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                expected = [(c["kind"], c["source"], c["id"]) for c in case["cells"]]
                parsed = [
                    (cell.kind, cell.source, cell.unique_id)
                    for cell in parse(case["text"])
                ]
                self.assertEqual(parsed, expected)

    def test_every_document_reads_the_suggestions_the_corpus_says(self) -> None:
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                expected = [(s["id"], s["changes"]) for s in case["suggestions"]]
                parsed = [
                    (suggestion.cell_id, [type(change).__name__ for change in AuthorDocDiff.from_suggestion(suggestion).changes])
                    for suggestion in parse_suggestions(case["text"])
                ]
                self.assertEqual(parsed, expected)

    def test_every_document_is_written_back_byte_for_byte(self) -> None:
        # Round-tripping through this library alone would let the two
        # implementations drift apart while both stayed self-consistent, so the
        # corpus pins the bytes rather than the behaviour.
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                written = Document(case["text"]).serialize()
                self.assertEqual(written, case["dumped"])

    def test_every_document_survives_a_round_trip(self) -> None:
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                cells = parse(case["text"])
                self.assertEqual(Document.from_cells(cells).cells, cells)


class Writing(unittest.TestCase):
    def test_a_cell_is_written_as_a_marker_and_its_text(self) -> None:
        written = Document.from_cells([MarkdownCell("Prose.", False, None, "m1")]).text
        self.assertEqual(written, '<!-- cell: markdown id="m1" -->\n\nProse.\n')

    def test_a_chapter_is_written_as_its_marker_alone(self) -> None:
        # A chapter names a place in the book; the prose under it is its own cell.
        written = Document.from_cells([ChapterCell("One", "", False, None, "c1")]).text
        self.assertEqual(written, '<!-- cell: chapter id="c1" title="One" -->\n')

    def test_a_part_is_written_as_its_marker_alone(self) -> None:
        # A part names a division of the story; the chapters under it are their
        # own cells, exactly as the prose under a chapter is.
        written = Document.from_cells([PartCell("Book One", "", False, None, "p1")]).text
        self.assertEqual(written, '<!-- cell: part id="p1" title="Book One" -->\n')

    def test_a_divider_is_written_as_its_marker_alone(self) -> None:
        # Where the author cuts the files, and nothing the reader ever meets.
        self.assertEqual(
            Document.from_cells([DividerCell("", False, None, "d1")]).text,
            '<!-- cell: divider id="d1" -->\n',
        )

    def test_a_divider_survives_the_round_trip(self) -> None:
        back = Document.from_cells([DividerCell()]).cells
        self.assertEqual(back[0].kind, DIVIDER)

    def test_a_cell_with_no_text_is_written_as_its_marker_alone(self) -> None:
        self.assertEqual(
            Document.from_cells([TableOfContentsCell("", False, None, "t1")]).text,
            '<!-- cell: contents id="t1" -->\n',
        )

    def test_an_unknown_kind_is_written_back_as_it_was_read(self) -> None:
        text = '<!-- cell: epigraph id="e1" attribution="Anon" -->\n\nA line.\n'
        self.assertEqual(Document(text).text, text)

    def test_a_quote_in_an_attribute_is_escaped_on_the_way_out(self) -> None:
        written = Document.from_cells([ChapterCell('She said "no"')]).text
        self.assertIn('title="She said \\"no\\""', written)


class Asking(unittest.TestCase):
    def test_a_document_says_which_of_its_cells_are_prose(self) -> None:
        document = Document.from_cells(
                [
                    ChapterCell("One"),
                    MarkdownCell("The lantern had gone out."),
                    TableOfContentsCell(),
                    MarkdownCell("The door stood open."),
                ]
            )

        self.assertEqual(
            [cell.source for cell in ProseCellsIterator(document)],
            ["The lantern had gone out.", "The door stood open."],
        )

    def test_a_document_with_no_title_page_says_it_is_anonymous(self) -> None:
        document = Document.from_cells([ChapterCell("One")])

        self.assertEqual(document.title_page.title, "")
        self.assertEqual(document.title, "Anonymous")


class ReplacingACell(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                MarkdownCell("The lantern had gone out.", False, None, "m1"),
                MarkdownCell("The door stood open.", False, None, "m2"),
            ]
        )

    def test_gives_a_new_document_with_the_cell_in_the_place_of_the_one_with_its_id(self) -> None:
        lantern = self.document.cell_with_id("m1")
        assert lantern is not None
        lit = lantern.with_source("The lantern was lit.")

        replaced = self.document.with_cell(lit)

        self.assertEqual(
            [cell.source for cell in replaced.cells],
            ["The lantern was lit.", "The door stood open."],
        )
        self.assertIn("The lantern was lit.", replaced.text)

    def test_leaves_the_document_it_is_asked_of_as_it_was(self) -> None:
        cells_before = list(self.document.cells)
        lit = MarkdownCell("The lantern was lit.", False, None, "m1")

        self.document.with_cell(lit)

        self.assertEqual(self.document.cells, cells_before)

    def test_gives_the_same_cells_when_no_cell_has_the_id(self) -> None:
        bell = MarkdownCell("A bell rang.", False, None, "m3")

        replaced = self.document.with_cell(bell)

        self.assertEqual(replaced.cells, self.document.cells)


# The story: "She saw the door." in c2, "He heard the bell." in c3.
# The concept points at "the bell." in c3, the event at all of c3.
SHE_SAW = MarkdownCell("She saw the door.", False, None, "c2")
HE_HEARD = MarkdownCell("He heard the bell.", False, None, "c3")
IT_RANG = MarkdownCell("It rang.", False, None, "c4")
THE_BELL = SalientConceptCell(
    "Bell", (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),), "What he heard.", False, None, "k1"
)
THE_PLOT = PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1")


class ChangingADocument(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells([SHE_SAW, HE_HEARD, THE_BELL, THE_PLOT])

    @parameterized.expand(
        [
            (
                "a_word_written_in_a_cell_before_them_leaves_them",
                MarkdownCell("She saw the old door.", False, None, "c2"),
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 18)),),
                StoryWordRange("c3", 0, 18),
            ),
            (
                "a_word_of_theirs_written_over_keeps_them",
                MarkdownCell("He heard the bells.", False, None, "c3"),
                (SalientConceptReference("r1", StoryWordRange("c3", 9, 19)),),
                StoryWordRange("c3", 0, 19),
            ),
            (
                "the_words_they_point_at_deleted_lose_them",
                MarkdownCell("He heard", False, None, "c3"),
                (),
                StoryWordRange("c3", 0, 8),
            ),
        ]
    )
    def test_with_a_cell_keeps_passages_and_events_on_their_words(
        self, _, cell: MarkdownCell, expected_references: tuple[SalientConceptReference, ...], expected_words: StoryWordRange
    ) -> None:
        new_document = self.document.with_cell(cell)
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


class DocumentWithCells(unittest.TestCase):
    def setUp(self) -> None:
        # The story: "She saw the door." in c2, "He heard the bell." in c3.
        # The concept points at "the bell." in c3, the event at all of c3.
        self.document = Document.from_cells(
            [
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell(
                    "Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"
                ),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
            ]
        )

    @parameterized.expand(
        [
            (
                "a_cell_added",
                [
                    MarkdownCell("She saw the door.", False, None, "c2"),
                    MarkdownCell("It rang.", False, None, "c4"),
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
                "She saw the door. It rang. He heard the bell.",
            ),
            (
                "a_cell_removed",
                [
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
                "He heard the bell.",
            ),
            (
                "the_cells_reordered",
                [
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    MarkdownCell("She saw the door.", False, None, "c2"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
                "He heard the bell. She saw the door.",
            ),
        ]
    )
    def test_the_story_is_told_in_the_order_of_the_cells(
        self, _, cells: list[Cell], expected_story: str
    ) -> None:
        changed = self.document.with_cells(cells)

        story_words = StoryWordsIterator(changed)
        words = [word.text for word in story_words]
        story = " ".join(words)
        self.assertEqual(story, expected_story)

    @parameterized.expand(
        [
            (
                "a_cell_is_added",
                [
                    MarkdownCell("She saw the door.", False, None, "c2"),
                    MarkdownCell("It rang.", False, None, "c4"),
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
            ),
            (
                "a_cell_before_them_is_removed",
                [
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
            ),
            (
                "the_cells_are_reordered",
                [
                    MarkdownCell("He heard the bell.", False, None, "c3"),
                    MarkdownCell("She saw the door.", False, None, "c2"),
                    SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                    PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                ],
            ),
        ]
    )
    def test_passages_and_events_keep_their_words_when(self, _, cells: list[Cell]) -> None:
        new_document = self.document.with_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the bell.")
        self.assertEqual(story_words.text(event.story_word_range), "He heard the bell.")

    def test_passages_and_events_lose_the_words_of_a_removed_cell(self) -> None:
        new_document = self.document.with_cells(
            [
                MarkdownCell("She saw the door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
            ]
        )
        changed = with_synchronized_passages(self.document, new_document)

        (concept,) = SalientConceptsIterator(changed)
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(concept.references, ())
        self.assertIsNone(event.story_word_range)

    def test_a_cell_added_points_at_the_words_it_sets(self) -> None:
        new_document = self.document.with_cells(
            [
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                SalientConceptCell("Door", [SalientConceptReference("r2", StoryWordRange("c2", 8, 17))], "What she saw.", False, None, "k2"),
            ]
        )
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (_, door) = SalientConceptsIterator(changed)
        (reference,) = door.references
        self.assertEqual(story_words.text(reference.story_word_range), "the door.")

    @parameterized.expand(
        [
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
        ]
    )
    def test_content_is_invariant_under_different_ordering_of_the_cells_when_prose_before_an_event_is_rewritten(self, *cells: Cell) -> None:
        new_document = self.document.with_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the bell.")
        self.assertEqual(story_words.text(event.story_word_range), "He heard the bell.")

    @parameterized.expand(
        [
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
            (
                MarkdownCell("She saw the door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 22))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the door.", False, None, "c2"),
                MarkdownCell("He heard the old bell.", False, None, "c3"),
            ),
        ]
    )
    def test_content_is_invariant_under_different_ordering_of_the_cells_when_the_events_own_prose_is_rewritten(self, *cells: Cell) -> None:
        new_document = self.document.with_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (event,) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the old bell.")
        self.assertEqual(story_words.text(event.story_word_range), "He heard the old bell.")

    @parameterized.expand(
        [
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
            (
                PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18)), PlotNode("n-door", StoryWordRange("c2", 8, 21))], [], "", False, None, "p1"),
                SalientConceptCell("Bell", [SalientConceptReference("r1", StoryWordRange("c3", 9, 18))], "What he heard.", False, None, "k1"),
                MarkdownCell("She saw the old door.", False, None, "c2"),
                MarkdownCell("He heard the bell.", False, None, "c3"),
            ),
        ]
    )
    def test_content_is_invariant_under_different_ordering_of_the_cells_when_a_new_event_is_set_against_new_prose(self, *cells: Cell) -> None:
        new_document = self.document.with_cells(cells)
        changed = with_synchronized_passages(self.document, new_document)

        story_words = StoryWordsIterator(changed)
        (concept,) = SalientConceptsIterator(changed)
        (reference,) = concept.references
        (plot,) = PlotsIterator(changed)
        (bell, door) = plot.nodes
        self.assertEqual(story_words.text(reference.story_word_range), "the bell.")
        self.assertEqual(story_words.text(bell.story_word_range), "He heard the bell.")
        self.assertEqual(story_words.text(door.story_word_range), "the old door.")


class ACellsCollections(unittest.TestCase):
    def test_a_plot_keeps_its_own_events_and_edges(self) -> None:
        nodes = [PlotNode("e1", None)]
        edges = [PlotEdge("x1", "e1", "e1")]
        plot = PlotCell("The door", nodes, edges)

        nodes.clear()
        edges.clear()

        self.assertEqual(plot.nodes, (PlotNode("e1", None),))
        self.assertEqual(plot.edges, (PlotEdge("x1", "e1", "e1"),))

    def test_a_concept_keeps_its_own_references(self) -> None:
        references = [SalientConceptReference("r1", StoryWordRange("c2", 0, 7))]
        concept = SalientConceptCell("Door", references)

        references.clear()

        self.assertEqual(concept.references, (SalientConceptReference("r1", StoryWordRange("c2", 0, 7)),))

    def test_an_unknown_cell_keeps_its_own_attributes(self) -> None:
        attrs = {"attribution": "Anon"}
        cell = UnknownCell("epigraph", attrs)

        attrs.clear()

        self.assertEqual(cell.attrs, {"attribution": "Anon"})

    def test_a_plots_events_cannot_be_changed_in_place(self) -> None:
        plot = PlotCell("The door", [PlotNode("e1", None)])

        with self.assertRaises(AttributeError):
            plot.nodes.append(PlotNode("e2", None))  # type: ignore[attr-defined]

    def test_a_plots_edges_cannot_be_changed_in_place(self) -> None:
        plot = PlotCell("The door", [PlotNode("e1", None)], [PlotEdge("x1", "e1", "e1")])

        with self.assertRaises(AttributeError):
            plot.edges.clear()  # type: ignore[attr-defined]

    def test_a_concepts_references_cannot_be_changed_in_place(self) -> None:
        concept = SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("c2", 0, 7))])

        with self.assertRaises(AttributeError):
            concept.references.clear()  # type: ignore[attr-defined]

    def test_an_unknown_cells_attributes_cannot_be_changed_in_place(self) -> None:
        cell = UnknownCell("epigraph", {"attribution": "Anon"})

        with self.assertRaises(TypeError):
            cell.attrs["attribution"] = "Someone"  # type: ignore[index]


class ChangingASection(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                ChapterCell("One", "", False, None, "ch1"),
                SHE_SAW,
                ChapterCell("Two", "", False, None, "ch2"),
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


class GettingACell(unittest.TestCase):
    def setUp(self) -> None:
        self.document = Document.from_cells(
            [
                MarkdownCell("The lantern had gone out.", False, None, "m1"),
                UnknownCell("epigraph", {}, "A line.", False, None, "e1"),
                UnknownCell("epigraph", {}, "Another line.", False, None, "e2"),
            ]
        )

    @parameterized.expand(
        [
            (
                "a_cell_of_a_known_type",
                MarkdownCell,
                "markdown",
                MarkdownCell("The lantern had gone out.", False, None, "m1"),
            ),
            (
                "the_first_of_two_cells_of_the_kind",
                UnknownCell,
                "epigraph",
                UnknownCell("epigraph", {}, "A line.", False, None, "e1"),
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


class Chapters(unittest.TestCase):
    def test_each_chapter_carries_the_prose_written_under_it(self) -> None:
        document = Document.from_cells(
                [
                    ChapterCell("One"),
                    MarkdownCell("The door stood open."),
                    ChapterCell("Two"),
                    MarkdownCell("It closed."),
                ]
            )
        self.assertEqual(
            [
                (title, chapter_lines.text())
                for title, chapter_lines in ChaptersIterator(document)
            ],
            [("One", "The door stood open."), ("Two", "It closed.")],
        )

    def test_a_part_divides_the_chapters_without_being_one(self) -> None:
        # A part names a run of chapters and carries no prose, so it is neither a
        # chapter of its own nor something falling into the one before it.
        document = Document.from_cells(
                [
                    PartCell("Day One"),
                    ChapterCell("One"),
                    MarkdownCell("The door stood open."),
                    PartCell("Day Two"),
                    ChapterCell("Two"),
                    MarkdownCell("It closed."),
                ]
            )
        self.assertEqual(
            [
                (title, chapter_lines.text())
                for title, chapter_lines in ChaptersIterator(document)
            ],
            [("One", "The door stood open."), ("Two", "It closed.")],
        )


class OnDisk(unittest.TestCase):
    def test_a_document_survives_being_saved_and_loaded(self) -> None:
        cells = [ImageCell("c.jpg"), ChapterCell("One")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"story{storydoc.EXTENSION}"
            Document.from_cells(cells, path).save()
            self.assertEqual(Document.load(path).cells, cells)


if __name__ == "__main__":
    unittest.main()


class SalientConcepts(unittest.TestCase):
    @parameterized.expand([
        (
            "no_concepts",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n',
            [],
        ),
        (
            "a_concept_without_word_ranges",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" -->\n'
            '\n'
            'What she saw.\n',
            [SalientConceptCell("Door", [], "What she saw.", False, None, "k1")],
        ),
        (
            "a_range_within_a_cell",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17" -->\n'
            '\n'
            'What she saw.\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "What she saw.", False, None, "k1")],
        ),
        (
            "a_range_of_one_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Her" words="r1:m1:0-3" -->\n',
            [SalientConceptCell("Her", (SalientConceptReference("r1", StoryWordRange("m1", 0, 3)),), "", False, None, "k1")],
        ),
        (
            "a_range_across_paragraphs_of_a_cell",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            'He heard the bell.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Arrival" words="r1:m1:8-27" -->\n',
            [SalientConceptCell("Arrival", (SalientConceptReference("r1", StoryWordRange("m1", 8, 27)),), "", False, None, "k1")],
        ),
        (
            "cells_other_than_markdown_hold_no_story_words",
            '<!-- cell: chapter title="One Night" -->\n'
            '\n'
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: note -->\n'
            '\n'
            'Not a story word.\n'
            '\n'
            '<!-- cell: markdown id="m2" -->\n'
            '\n'
            'He heard the bell.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Him" words="r1:m2:0-2" -->\n'
            '\n'
            'The one who heard.\n',
            [SalientConceptCell("Him", (SalientConceptReference("r1", StoryWordRange("m2", 0, 2)),), "The one who heard.", False, None, "k1")],
        ),
        (
            "a_run_without_a_letter_or_a_digit_is_not_a_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She — saw 2 doors.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Seeing" words="r1:m1:0-11" -->\n',
            [SalientConceptCell("Seeing", (SalientConceptReference("r1", StoryWordRange("m1", 0, 11)),), "", False, None, "k1")],
        ),
        (
            "a_run_of_letters_outside_ascii_alone_is_not_a_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw é café.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Café" words="r1:m1:10-15" -->\n',
            [SalientConceptCell("Café", (SalientConceptReference("r1", StoryWordRange("m1", 10, 15)),), "", False, None, "k1")],
        ),
        (
            "the_words_of_a_comment_in_a_markdown_cell_are_story_words",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw <!-- a note --> the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:24-33" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 24, 33)),), "", False, None, "k1")],
        ),
        (
            "ranges_keep_the_order_they_are_written_in",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
            [
                SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("m1", 8, 17)), SalientConceptReference("r2", StoryWordRange("m1", 0, 7))], "", False, None, "k1")
            ],
        ),
        (
            "ranges_written_wrong_are_skipped",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, x, 5-, -1, r2:m1:0-3" -->\n',
            [
                SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("m1", 8, 17)), SalientConceptReference("r2", StoryWordRange("m1", 0, 3))], "", False, None, "k1")
            ],
        ),
        (
            "a_range_past_the_end_of_the_story_covers_no_text",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:40-50" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 40, 50)),), "", False, None, "k1")],
        ),
        (
            "a_range_running_past_the_end_covers_the_words_up_to_the_end",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-50" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 50)),), "", False, None, "k1")],
        ),
        (
            "several_concepts_in_the_order_of_the_document",
            '<!-- cell: salient-concept id="k1" title="Bell" words="r1:m2:9-18" -->\n'
            '\n'
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: markdown id="m2" -->\n'
            '\n'
            'He heard the bell.\n'
            '\n'
            '<!-- cell: salient-concept id="k2" title="Door" words="r1:m1:8-17" -->\n',
            [
                SalientConceptCell("Bell", (SalientConceptReference("r1", StoryWordRange("m2", 9, 18)),), "", False, None, "k1"),
                SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "", False, None, "k2"),
            ],
        ),
        (
            "concepts_may_share_words",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17" -->\n'
            '\n'
            '<!-- cell: salient-concept id="k2" title="Seeing" words="r1:m1:0-17" -->\n',
            [
                SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "", False, None, "k1"),
                SalientConceptCell("Seeing", (SalientConceptReference("r1", StoryWordRange("m1", 0, 17)),), "", False, None, "k2"),
            ],
        ),
    ])
    def test_are_read_with_the_story_text_their_word_ranges_cover(
        self, _, text: str, expected: list[SalientConceptCell]
    ) -> None:
        document = Document(text)

        salient_concepts_iterator = SalientConceptsIterator(document)

        salient_concepts = list(salient_concepts_iterator)

        self.assertEqual(salient_concepts, expected)

    @patch("authordoc.parser.parser.uuid4", return_value=UUID("3f1c0e2a-0000-4000-8000-000000000001"))
    def test_a_reference_written_without_an_id_is_given_one(self, _uuid4) -> None:
        document = Document(
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="m1:8-17" -->\n'
        )

        salient_concepts_iterator = SalientConceptsIterator(document)

        salient_concepts = list(salient_concepts_iterator)

        self.assertEqual(
            salient_concepts,
            [
                SalientConceptCell("Door", [
                        SalientConceptReference("3f1c0e2a-0000-4000-8000-000000000001", StoryWordRange("m1", 8, 17)),
                    ], "", False, None, "k1")
            ],
        )

    def test_are_written_with_the_ids_of_their_references(self) -> None:
        written = Document.from_cells([
            SalientConceptCell("Door", [
                    SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),
                    SalientConceptReference("r2", StoryWordRange("m1", 0, 7)),
                ], "", False, None, "k1")
        ]).text

        self.assertEqual(written, '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n')


class Plots(unittest.TestCase):
    @parameterized.expand([
        (
            "no_plots",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n',
            [],
        ),
        (
            "a_plot_without_nodes_or_edges",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="The door" -->\n'
            '\n'
            'She finds the door.\n',
            [PlotCell("The door", [], [], "She finds the door.", False, None, "k1")],
        ),
        (
            "nodes_in_the_order_they_are_written",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: markdown id="m2" -->\n'
            '\n'
            'He heard the bell.\n'
            '\n'
            '<!-- cell: plot id="k1" title="The bell" nodes="n-bell:m2:9-18, n-door:m1:8-17" -->\n'
            '\n'
            'He hears the bell.\n',
            [
                PlotCell("The bell", [
                        PlotNode("n-bell", StoryWordRange("m2", 9, 18)),
                        PlotNode("n-door", StoryWordRange("m1", 8, 17)),
                    ], [], "He hears the bell.", False, None, "k1")
            ],
        ),
        (
            "edges_from_one_node_to_another",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="Seeing" nodes="n-she:m1:0-3, n-saw:m1:4-7, n-door:m1:8-17" '
            'edges="e-1:n-she>n-saw, e-2:n-she>n-door, e-3:n-saw>n-door" -->\n',
            [
                PlotCell("Seeing", [
                        PlotNode("n-she", StoryWordRange("m1", 0, 3)),
                        PlotNode("n-saw", StoryWordRange("m1", 4, 7)),
                        PlotNode("n-door", StoryWordRange("m1", 8, 17)),
                    ], [
                        PlotEdge("e-1", "n-she", "n-saw"),
                        PlotEdge("e-2", "n-she", "n-door"),
                        PlotEdge("e-3", "n-saw", "n-door"),
                    ], "", False, None, "k1")
            ],
        ),
        (
            "entries_that_are_not_nodes_or_edges_are_left_out",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="Seeing" nodes="n-she:m1:0-3, 2-3" edges="e-1:n-she, e-2:n-she>n-she" -->\n',
            [
                PlotCell("Seeing", [PlotNode("n-she", StoryWordRange("m1", 0, 3))], [PlotEdge("e-2", "n-she", "n-she")], "", False, None, "k1")
            ],
        ),
    ])
    def test_are_read_with_their_nodes_and_edges(
        self, _, text: str, expected: list[PlotCell]
    ) -> None:
        document = Document(text)

        plots_iterator = PlotsIterator(document)

        plots = list(plots_iterator)

        self.assertEqual(plots, expected)


class PlotEvents(unittest.TestCase):
    THE_PLOT = (
        '<!-- cell: plot id="p2" title="Captain Varn and her daughter" edges="x1:e1>e2" -->\n'
        '\n'
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        '<li id="e1" timestamp="1.1" place="h1" characters="v1, d1" words="m1:412-468">'
        'Captain Varn watches the news with her daughter.</li>\n'
        '<li id="e2" timestamp="1.4" place="c1" characters="v1">'
        'Varn is given command of the corvette.</li>\n'
        '</ol>\n'
    )

    def test_are_read_with_their_timestamp_place_characters_words_and_summary(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        self.assertEqual(
            plot,
            PlotCell(
                "Captain Varn and her daughter",
                [
                    PlotNode(
                        "e1",
                        StoryWordRange("m1", 412, 468),
                        "1.1",
                        "h1",
                        ["v1", "d1"],
                        "Captain Varn watches the news with her daughter.",
                    ),
                    PlotNode(
                        "e2",
                        None,
                        "1.4",
                        "c1",
                        ["v1"],
                        "Varn is given command of the corvette.",
                    ),
                ],
                [PlotEdge("x1", "e1", "e2")],
                "How Captain Varn gave her life to buy her daughter time.",
                False,
                None,
                "p2",
            ),
        )

    def test_are_written_in_the_order_the_plot_gives_them(self) -> None:
        plot = PlotCell(
            "The door",
            [
                PlotNode("e2", None, "1.2", "h2", [], "She opens the door."),
                PlotNode("e1", StoryWordRange("m1", 8, 17), "1.1", "h2", ["v1"], "She finds the door."),
            ],
            [PlotEdge("x1", "e1", "e2")],
            "She finds a door, and opens it.",
            False,
            None,
            "p1",
        )

        written = Document.from_cells([plot]).text

        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" edges="x1:e1>e2" -->\n'
            '\n'
            '<ol title="She finds a door, and opens it.">\n'
            '<li id="e2" timestamp="1.2" place="h2">She opens the door.</li>\n'
            '<li id="e1" timestamp="1.1" place="h2" characters="v1" words="m1:8-17">She finds the door.</li>\n'
            '</ol>\n',
        )

    def test_are_kept_when_the_overview_is_rewritten(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        redescribed = plot.with_overview("How a mother bought her daughter time.")

        self.assertEqual(redescribed.overview, "How a mother bought her daughter time.")
        self.assertEqual(redescribed.nodes, plot.nodes)

    def test_are_read_again_from_the_body_when_the_body_is_rewritten(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        rewritten = plot.with_source(
            '<ol title="A mother.">\n'
            '<li id="e1" timestamp="2.1" place="o1">Varn calls her daughter.</li>\n'
            '</ol>'
        )

        self.assertEqual(rewritten.overview, "A mother.")
        self.assertEqual(
            rewritten.nodes, (PlotNode("e1", None, "2.1", "o1", [], "Varn calls her daughter."),)
        )
        self.assertEqual(rewritten.edges, plot.edges)

    def test_are_found_by_their_id(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        found = plot.get_node_by_id("e2")

        self.assertEqual(found, plot.nodes[1])

    def test_an_id_no_event_has_is_not_found(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        with self.assertRaises(KeyError):
            plot.get_node_by_id("e3")

    def test_take_a_new_moment_place_characters_summary_and_words_one_at_a_time(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        event, _ = plot.nodes

        timed = event.with_timestamp("2.1")
        moved = timed.with_place(PlaceCell("Orbit", "", False, None, "o1"))
        recast = moved.with_characters([CharacterCell("Lia", "", False, None, "d1")])
        retold = recast.with_summary("Varn calls her daughter.")
        untold = retold.with_story_word_range(None)

        self.assertEqual(untold, PlotNode("e1", None, "2.1", "o1", ["d1"], "Varn calls her daughter."))
        self.assertEqual(event.summary, "Captain Varn watches the news with her daughter.")

    def test_happen_in_no_place_once_given_none(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        event, _ = plot.nodes

        nowhere = event.with_place(None)

        self.assertEqual(nowhere.place_id, "")

    @parameterized.expand(
        [
            ("the_place_of_its_id", "h1", PlaceCell("Varn's house", "", False, None, "h1")),
            ("none_when_no_cell_has_its_id", "h9", None),
            ("none_when_the_cell_of_its_id_is_not_a_place", "v1", None),
        ]
    )
    def test_find_in_the_document(self, _, place_id: str, expected: PlaceCell | None) -> None:
        document = Document.from_cells(
            [
                PlaceCell("Varn's house", "", False, None, "h1"),
                CharacterCell("Captain Varn", "", False, None, "v1"),
            ]
        )
        event = PlotNode("e1", None, "1.1", place_id, [], "")

        place = event.place(document)

        self.assertEqual(place, expected)

    @parameterized.expand(
        [
            (
                "the_characters_of_their_ids_in_the_events_order",
                ["d1", "v1"],
                [
                    CharacterCell("Lia", "", False, None, "d1"),
                    CharacterCell("Captain Varn", "", False, None, "v1"),
                ],
            ),
            ("no_character_when_no_cell_has_its_id", ["v9"], []),
            ("no_character_when_the_cell_of_its_id_is_not_a_character", ["h1"], []),
            ("no_characters_when_the_event_references_none", [], []),
        ]
    )
    def test_find_their_characters_in_the_document(
        self, _, character_ids: list[str], expected: list[CharacterCell]
    ) -> None:
        document = Document.from_cells(
            [
                PlaceCell("Varn's house", "", False, None, "h1"),
                CharacterCell("Captain Varn", "", False, None, "v1"),
                CharacterCell("Lia", "", False, None, "d1"),
            ]
        )
        event = PlotNode("e1", None, "1.1", "", character_ids, "")

        characters = event.characters(document)

        self.assertEqual(characters, expected)

    def test_one_is_put_in_place_of_the_event_of_its_id(self) -> None:
        document = Document(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        first, second = plot.nodes
        retold = second.with_summary("Varn takes command of the corvette.")

        replotted = plot.with_node(retold)

        self.assertEqual(replotted.nodes, (first, retold))
        self.assertEqual(replotted.edges, plot.edges)
        self.assertEqual(plot.nodes, (first, second))


class PlotEdges(unittest.TestCase):
    def test_belong_to_the_plot_that_has_them(self) -> None:
        the_door = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None)],
            [PlotEdge("x1", "e1", "e2")],
            "",
            False,
            None,
            "p1",
        )
        the_bell = PlotCell(
            "The bell",
            [PlotNode("e3", None), PlotNode("e4", None)],
            [PlotEdge("x2", "e3", "e4")],
            "",
            False,
            None,
            "p2",
        )
        document = Document.from_cells([the_door, the_bell])

        plot = get_plot_of_edge(document, PlotEdge("x2", "e3", "e4"))

        self.assertEqual(plot.title, "The bell")


class PlotNodes(unittest.TestCase):
    def setUp(self) -> None:
        the_door = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None)],
            [PlotEdge("x1", "e1", "e2")],
            "",
            False,
            None,
            "p1",
        )
        the_bell = PlotCell(
            "The bell",
            [PlotNode("e3", None), PlotNode("e4", None)],
            [PlotEdge("x2", "e3", "e4")],
            "",
            False,
            None,
            "p2",
        )
        self.document = Document.from_cells([the_door, the_bell])

    @parameterized.expand(
        [
            ("in_the_first_plot", PlotNode("e1", None), "The door"),
            ("in_the_second_plot", PlotNode("e4", None), "The bell"),
        ]
    )
    def test_belong_to_the_plot_that_has_them(self, _, node: PlotNode, expected_title: str) -> None:
        plot = get_plot_of_node(self.document, node)

        self.assertEqual(plot.title, expected_title)


class PlotEdgesOfAnEvent(unittest.TestCase):
    def setUp(self) -> None:
        # e1 leads to e2 and to e3, and e2 leads to e3.
        self.plot = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None), PlotNode("e3", None)],
            [PlotEdge("x1", "e1", "e2"), PlotEdge("x2", "e1", "e3"), PlotEdge("x3", "e2", "e3")],
            "",
            False,
            None,
            "p1",
        )

    @parameterized.expand(
        [
            ("none_lead_to_the_first_event", PlotNode("e1", None), []),
            ("one_leads_to_an_event", PlotNode("e2", None), [PlotEdge("x1", "e1", "e2")]),
            (
                "two_lead_to_an_event",
                PlotNode("e3", None),
                [PlotEdge("x2", "e1", "e3"), PlotEdge("x3", "e2", "e3")],
            ),
        ]
    )
    def test_inbound_are_the_edges_that_lead_to_the_event(
        self, _, node: PlotNode, expected: list[PlotEdge]
    ) -> None:
        inbound = self.plot.inbound_edges(node)

        self.assertEqual(inbound, expected)

    @parameterized.expand(
        [
            (
                "two_leave_an_event",
                PlotNode("e1", None),
                [PlotEdge("x1", "e1", "e2"), PlotEdge("x2", "e1", "e3")],
            ),
            ("one_leaves_an_event", PlotNode("e2", None), [PlotEdge("x3", "e2", "e3")]),
            ("none_leave_the_last_event", PlotNode("e3", None), []),
        ]
    )
    def test_outbound_are_the_edges_that_leave_the_event(
        self, _, node: PlotNode, expected: list[PlotEdge]
    ) -> None:
        outbound = self.plot.outbound_edges(node)

        self.assertEqual(outbound, expected)


class PlotConcepts(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->\n'
        '\n'
        'A mother puts her child first.\n'
        '<!-- cell: salient-concept id="k2" title="The promise" -->\n'
        '\n'
        'A promise is kept whatever it costs.\n'
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" concepts="k2, k1" -->\n'
        '\n'
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        '</ol>\n'
    )

    def test_are_the_salient_concepts_the_plot_references_in_its_order(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        concepts = plot.concepts(document)

        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    def test_leave_out_a_concept_the_document_no_longer_has(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        motherhood, _ = SalientConceptsIterator(document)
        without_the_promise = Document.from_cells([motherhood, plot])

        concepts = plot.concepts(without_the_promise)

        self.assertEqual(concepts, [motherhood])

    def test_are_the_ones_given_when_replaced(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        motherhood, _ = SalientConceptsIterator(document)

        referencing = plot.with_concepts([motherhood])

        concepts = referencing.concepts(document)
        self.assertEqual(concepts, [motherhood])

    def test_are_written_into_the_plots_marker(self) -> None:
        motherhood = SalientConceptCell("Motherhood", [], "", False, None, "k1")
        promise = SalientConceptCell("The promise", [], "", False, None, "k2")
        plot = PlotCell("The door", [], [], "She finds the door.", False, None, "p1")

        referencing = plot.with_concepts([motherhood, promise])

        written = Document.from_cells([referencing]).text

        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" concepts="k1, k2" -->\n'
            '\n'
            '<ol title="She finds the door.">\n'
            '</ol>\n',
        )

    def test_are_kept_when_the_body_is_rewritten(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        rewritten = plot.with_source('<ol title="A mother.">\n</ol>')

        concepts = rewritten.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    def test_are_kept_when_the_plot_is_retitled(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        retitled = plot.with_title("A mother")

        concepts = retitled.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((retitled.title, concepts), ("A mother", [promise, motherhood]))

    def test_are_kept_when_the_events_change(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        nodes = (PlotNode("e1", None, "1", "h1", [], "Varn calls her daughter."),)

        with_the_nodes = plot.with_nodes(nodes)

        concepts = with_the_nodes.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((with_the_nodes.nodes, concepts), (nodes, [promise, motherhood]))

    def test_are_kept_when_the_edges_change(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        edges = (PlotEdge("x1", "e1", "e2"),)

        with_the_edges = plot.with_edges(edges)

        concepts = with_the_edges.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((with_the_edges.edges, concepts), (edges, [promise, motherhood]))


class StoryWordRanges(unittest.TestCase):
    @parameterized.expand([
        ("sharing_characters", StoryWordRange("c2", 2, 6), StoryWordRange("c2", 4, 8), True),
        ("sharing_one_character", StoryWordRange("c2", 2, 5), StoryWordRange("c2", 4, 8), True),
        ("one_inside_the_other", StoryWordRange("c2", 2, 8), StoryWordRange("c2", 4, 5), True),
        ("one_ending_where_the_other_starts", StoryWordRange("c2", 2, 4), StoryWordRange("c2", 4, 8), False),
        ("apart", StoryWordRange("c2", 2, 3), StoryWordRange("c2", 4, 8), False),
        ("in_different_cells", StoryWordRange("c2", 2, 6), StoryWordRange("c3", 4, 8), False),
    ])
    def test_overlap_when_they_share_a_character_of_a_cell(
        self, _, one: StoryWordRange, other: StoryWordRange, expected: bool
    ) -> None:
        overlapping = one.overlaps(other)
        overlapping_the_other_way = other.overlaps(one)

        self.assertEqual((overlapping, overlapping_the_other_way), (expected, expected))


class StoryText(unittest.TestCase):
    @parameterized.expand([
        (
            "a_range_within_a_cell",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n',
            2,
            3,
            "the door.",
        ),
        (
            "a_range_of_one_word",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n',
            0,
            0,
            "She",
        ),
        (
            "a_range_across_paragraphs_of_a_cell",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            'He heard the bell.\n',
            2,
            5,
            "the door.\n\nHe heard",
        ),
        (
            "cells_other_than_markdown_hold_no_story_words",
            '<!-- cell: chapter title="One Night" -->\n'
            '\n'
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: note -->\n'
            '\n'
            'Not a story word.\n'
            '\n'
            '<!-- cell: markdown -->\n'
            '\n'
            'He heard the bell.\n',
            4,
            4,
            "He",
        ),
        (
            "a_run_without_a_letter_or_a_digit_is_not_a_word",
            '<!-- cell: markdown -->\n'
            '\n'
            'She — saw 2 doors.\n',
            0,
            2,
            "She — saw 2",
        ),
        (
            "a_run_of_letters_outside_ascii_alone_is_not_a_word",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw é café.\n',
            2,
            2,
            "café.",
        ),
        (
            "the_words_of_a_comment_in_a_markdown_cell_are_story_words",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw <!-- a note --> the door.\n',
            4,
            5,
            "the door.",
        ),
    ])
    def test_is_the_text_the_story_words_cover(
        self, _, text: str, start_word_idx: int, end_word_idx: int, expected: str
    ) -> None:
        document = Document(text)
        story_words = StoryWordsIterator(document)
        words = list(story_words)
        first_word = words[start_word_idx]
        last_word = words[end_word_idx]
        story_word_range = StoryWordRange(
            first_word.cell_id,
            first_word.start_character_offset_in_cell,
            last_word.end_character_offset_in_cell,
        )

        story_text = story_words.text(story_word_range)

        self.assertEqual(story_text, expected)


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


class PlotCharacters(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: character id="v1" title="Captain Varn" -->\n'
        "\n"
        '<!-- cell: character id="d1" title="Lia" -->\n'
        "\n"
        '<!-- cell: place id="h1" title="Varn\'s house" -->\n'
        "\n"
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" characters="d1, h1, x9, v1" -->\n'
        "\n"
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        "</ol>\n"
    )

    def test_are_the_characters_the_plot_follows_in_its_order_leaving_out_what_is_no_character(self) -> None:
        document = Document(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        characters = plot.characters(document)

        varn = document.cell_with_id("v1")
        lia = document.cell_with_id("d1")
        self.assertEqual(characters, [lia, varn])

    @parameterized.expand(
        [
            ("its_overview_is_rewritten", lambda plot: plot.with_overview("A mother.")),
            ("its_events_change", lambda plot: plot.with_nodes([PlotNode("e1", None)])),
            ("its_concepts_change", lambda plot: plot.with_concepts([])),
            ("it_is_folded", lambda plot: plot.with_folded(True)),
        ]
    )
    def test_are_kept_when(self, _, change: Callable[[PlotCell], PlotCell]) -> None:
        plot = PlotCell("The door", [], [], "", False, None, "p1", [], ["v1", "d1"])

        changed = change(plot)

        self.assertEqual(changed._characters, ("v1", "d1"))

    def test_are_written_into_the_plots_marker(self) -> None:
        varn = CharacterCell("Captain Varn", "", False, None, "v1")
        lia = CharacterCell("Lia", "", False, None, "d1")
        plot = PlotCell("The door", [], [], "She finds the door.", False, None, "p1")

        following = plot.with_characters([varn, lia])

        written = Document.from_cells([following]).text
        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" characters="v1, d1" -->\n'
            "\n"
            '<ol title="She finds the door.">\n'
            "</ol>\n",
        )


class CharacterConcepts(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->\n'
        "\n"
        '<!-- cell: salient-concept id="k2" title="The promise" -->\n'
        "\n"
        '<!-- cell: character id="v1" title="Captain Varn" concepts="k2, v1, x9, k1" -->\n'
        "\n"
        "She left the fleet.\n"
    )

    def test_are_the_concepts_the_character_supports_in_its_order_leaving_out_what_is_no_concept(self) -> None:
        document = Document(self.THE_STORY)
        varn = document.cell_with_id("v1")

        concepts = varn.concepts(document)

        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    @parameterized.expand(
        [
            ("its_backstory_is_rewritten", lambda character: character.with_source("She came back.")),
            ("it_is_folded", lambda character: character.with_folded(True)),
        ]
    )
    def test_are_kept_when(self, _, change: Callable[[CharacterCell], CharacterCell]) -> None:
        character = CharacterCell("Captain Varn", "", False, None, "v1", ["k1", "k2"])

        changed = change(character)

        self.assertEqual(changed._concepts, ("k1", "k2"))

    def test_are_written_into_the_characters_marker(self) -> None:
        motherhood = SalientConceptCell("Motherhood", [], "", False, None, "k1")
        character = CharacterCell("Captain Varn", "She left the fleet.", False, None, "v1")

        supporting = character.with_concepts([motherhood])

        written = Document.from_cells([supporting]).text
        self.assertEqual(
            written,
            '<!-- cell: character id="v1" title="Captain Varn" concepts="k1" -->\n'
            "\n"
            "She left the fleet.\n",
        )


class PlaceParent(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: character id="v1" title="Varn" -->\n'
    )

    @parameterized.expand(
        [
            ("the_place_of_its_id", "en", "en"),
            ("none_when_no_cell_has_its_id", "x9", None),
            ("none_when_the_cell_of_its_id_is_not_a_place", "v1", None),
            ("none_when_it_names_none", "", None),
        ]
    )
    def test_is(self, _, parent_id: str, expected: str | None) -> None:
        document = Document(self.THE_STORY)
        place = PlaceCell("The lane", "", False, None, "l1", parent_id)

        parent = place.parent(document)

        self.assertEqual(None if parent is None else parent.unique_id, expected)

    @parameterized.expand(
        [
            ("the_place_given", PlaceCell("England", "", False, None, "en"), "en"),
            ("none_given_none", None, ""),
        ]
    )
    def test_is_replaced_by(self, _, parent: PlaceCell | None, expected: str) -> None:
        place = PlaceCell("Hollowmere village", "", False, None, "hv", "x9")

        placed = place.with_parent(parent)

        self.assertEqual(placed._parent, expected)

    @parameterized.expand(
        [
            ("its_description_is_rewritten", lambda place: place.with_source("A village of weavers.")),
            ("it_is_folded", lambda place: place.with_folded(True)),
        ]
    )
    def test_is_kept_when(self, _, change: Callable[[PlaceCell], PlaceCell]) -> None:
        place = PlaceCell("Hollowmere village", "", False, None, "hv", "en")

        changed = change(place)

        self.assertEqual(changed._parent, "en")

    def test_is_written_into_the_places_marker(self) -> None:
        england = PlaceCell("England", "", False, None, "en")
        village = PlaceCell("Hollowmere village", "A village of weavers.", False, None, "hv")

        placed = village.with_parent(england)

        written = Document.from_cells([placed]).text
        self.assertEqual(
            written,
            '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
            "\n"
            "A village of weavers.\n",
        )


class PlaceAncestors(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("every_place_up_to_the_outermost_the_nearest_first", "hv", ["hv", "en"]),
            ("none_for_the_outermost", "", []),
            ("none_when_its_parent_is_gone", "x9", []),
            ("none_when_the_places_it_lies_within_lie_within_one_another_in_a_circle", "a", []),
        ]
    )
    def test_are(self, _, parent_id: str, expected: list[str]) -> None:
        document = Document(self.THE_STORY)
        place = PlaceCell("The lane", "", False, None, "ln", parent_id)

        ancestors = place.ancestors(document)

        self.assertEqual([ancestor.unique_id for ancestor in ancestors], expected)


class DocumentPlaces(unittest.TestCase):
    @parameterized.expand(
        [
            (
                "the_places_that_lie_within_no_other_in_the_order_of_the_story",
                '<!-- cell: place id="en" title="England" -->\n'
                "\n"
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
                "\n"
                '<!-- cell: place id="ws" title="Westmarch" -->\n',
                ["en", "ws"],
            ),
            (
                "the_places_whose_parent_is_gone_or_that_lie_within_one_another_in_a_circle",
                '<!-- cell: place id="o" title="Orbit" parent="x9" -->\n'
                "\n"
                '<!-- cell: place id="a" title="A" parent="b" -->\n'
                "\n"
                '<!-- cell: place id="b" title="B" parent="a" -->\n',
                ["o", "a", "b"],
            ),
        ]
    )
    def test_are(self, _, written: str, expected: list[str]) -> None:
        document = Document(written)

        places = TopLevelPlacesIterator(document)

        self.assertEqual([place.unique_id for place in places], expected)


class PlaceChildren(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->\n'
        "\n"
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("the_places_whose_parent_it_is_in_the_order_of_the_story", "en", ["hv", "hg"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are(self, _, place_id: str, expected: list[str]) -> None:
        document = Document(self.THE_STORY)
        place = PlaceCell("", "", False, None, place_id)

        children = place.children(document)

        self.assertEqual([child.unique_id for child in children], expected)


class NestedPlaces(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->\n'
        "\n"
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="mk" title="The market" parent="hg" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("every_one_breadth_first", "en", ["hv", "hg", "ln", "mk"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are_walked_breadth_first(self, _, place_id: str, expected: list[str]) -> None:
        document = Document(self.THE_STORY)
        place = PlaceCell("", "", False, None, place_id)

        places_breadth_first = BreadthFirstPlacesIterator(document, place)

        self.assertEqual([nested.unique_id for nested in places_breadth_first], expected)

    @parameterized.expand(
        [
            ("every_one_depth_first", "en", ["hv", "ln", "hg", "mk"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are_walked_depth_first(self, _, place_id: str, expected: list[str]) -> None:
        document = Document(self.THE_STORY)
        place = PlaceCell("", "", False, None, place_id)

        places_depth_first = DepthFirstPlacesIterator(document, place)

        self.assertEqual([nested.unique_id for nested in places_depth_first], expected)
