import unittest

from authordoc.storydoc import cells


class BlurbTextOfABlurbCell(unittest.TestCase):
    def test_is_the_text_under_the_marker(self) -> None:
        blurb = cells.BlurbCell.deserialize('<!-- cell: blurb id="b1" -->\n\nA woman loses her name.')

        self.assertEqual(blurb.blurb_text, "A woman loses her name.")

    def test_is_written_under_the_marker_once_set(self) -> None:
        blurb = cells.BlurbCell("A woman loses her name.", False, "b1")

        blurb.set_blurb_text("A woman finds her name.")

        self.assertEqual(
            [blurb.blurb_text, blurb.serialize()],
            ["A woman finds her name.", '<!-- cell: blurb id="b1" -->\n\nA woman finds her name.'],
        )
