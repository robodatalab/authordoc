import unittest

from parameterized import parameterized

from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange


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
            [SalientConceptCell("Door", [], "What she saw.", False, "k1")],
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
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "What she saw.", False, "k1")],
        ),
        (
            "a_range_of_one_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Her" words="r1:m1:0-3" -->\n',
            [SalientConceptCell("Her", (SalientConceptReference("r1", StoryWordRange("m1", 0, 3)),), "", False, "k1")],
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
            [SalientConceptCell("Arrival", (SalientConceptReference("r1", StoryWordRange("m1", 8, 27)),), "", False, "k1")],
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
            [SalientConceptCell("Him", (SalientConceptReference("r1", StoryWordRange("m2", 0, 2)),), "The one who heard.", False, "k1")],
        ),
        (
            "a_run_without_a_letter_or_a_digit_is_not_a_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She — saw 2 doors.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Seeing" words="r1:m1:0-11" -->\n',
            [SalientConceptCell("Seeing", (SalientConceptReference("r1", StoryWordRange("m1", 0, 11)),), "", False, "k1")],
        ),
        (
            "a_run_of_letters_outside_ascii_alone_is_not_a_word",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw é café.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Café" words="r1:m1:10-15" -->\n',
            [SalientConceptCell("Café", (SalientConceptReference("r1", StoryWordRange("m1", 10, 15)),), "", False, "k1")],
        ),
        (
            "the_words_of_a_comment_in_a_markdown_cell_are_story_words",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw <!-- a note --> the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:24-33" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 24, 33)),), "", False, "k1")],
        ),
        (
            "ranges_keep_the_order_they_are_written_in",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
            [
                SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("m1", 8, 17)), SalientConceptReference("r2", StoryWordRange("m1", 0, 7))], "", False, "k1")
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
                SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("m1", 8, 17)), SalientConceptReference("r2", StoryWordRange("m1", 0, 3))], "", False, "k1")
            ],
        ),
        (
            "a_range_past_the_end_of_the_story_covers_no_text",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:40-50" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 40, 50)),), "", False, "k1")],
        ),
        (
            "a_range_running_past_the_end_covers_the_words_up_to_the_end",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-50" -->\n',
            [SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 50)),), "", False, "k1")],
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
                SalientConceptCell("Bell", (SalientConceptReference("r1", StoryWordRange("m2", 9, 18)),), "", False, "k1"),
                SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "", False, "k2"),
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
                SalientConceptCell("Door", (SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),), "", False, "k1"),
                SalientConceptCell("Seeing", (SalientConceptReference("r1", StoryWordRange("m1", 0, 17)),), "", False, "k2"),
            ],
        ),
    ])
    def test_are_read_with_the_story_text_their_word_ranges_cover(
        self, _, text: str, expected: list[SalientConceptCell]
    ) -> None:
        document = Document.deserialize(text)

        salient_concepts_iterator = SalientConceptsIterator(document)

        salient_concepts = list(salient_concepts_iterator)

        self.assertEqual(salient_concepts, expected)
