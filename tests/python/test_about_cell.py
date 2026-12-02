import unittest

from authordoc.storydoc import cells


class AuthorsBioOfAnAboutCell(unittest.TestCase):
    def test_is_the_text_under_the_marker(self) -> None:
        about = cells.AboutCell.deserialize(
            '<!-- cell: about id="a1" website="writer.example" -->\n\nA. Writer writes about doors.'
        )

        self.assertEqual(about.authors_bio, "A. Writer writes about doors.")

    def test_is_written_under_the_marker_once_set(self) -> None:
        about = cells.AboutCell("", "writer.example", "", "", "A. Writer writes about doors.", False, "a1")

        about.set_authors_bio("A. Writer writes about bells.")

        self.assertEqual(
            [about.authors_bio, about.serialize()],
            [
                "A. Writer writes about bells.",
                '<!-- cell: about id="a1" website="writer.example" -->\n\nA. Writer writes about bells.',
            ],
        )
