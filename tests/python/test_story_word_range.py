import unittest

from parameterized import parameterized

from authordoc.storydoc.cells.story_word_range import StoryWordRange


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
