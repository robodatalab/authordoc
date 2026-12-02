import unittest

from authordoc.iterators.story_lines_iterator import StoryLinesIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.blurb_cell import BlurbCell
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.note_cell import NoteCell
from authordoc.storydoc.cells.recap_cell import RecapCell
from authordoc.storydoc.cells.table_of_contents_cell import TableOfContentsCell
from authordoc.storydoc.cells.title_page_cell import TitlePageCell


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

        self.assertEqual(
            [line for _, line in StoryLinesIterator(document, [lantern])],
            ["The lantern had gone out.", "She did not light it."],
        )

    def test_are_the_same_when_a_cell_that_holds_a_line_separator_has_a_suggestion_on(self) -> None:
        first_markdown = MarkdownCell("One.\u2028Two.", False, "c1")
        first_markdown.start_suggestion()
        second_markdown = MarkdownCell("Three.", False, "c2")
        document = Document.from_cells([first_markdown, second_markdown])
        story_lines = StoryLinesIterator(document)

        lines = [line for _, line in story_lines]

        self.assertEqual(lines, ["One.", "Two.", "Three."])
