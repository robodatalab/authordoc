import unittest

from parameterized import parameterized

from authordoc.iterators.story_words_iterator import StoryWordsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.story_word_range import StoryWordRange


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
        document = Document.deserialize(text)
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
