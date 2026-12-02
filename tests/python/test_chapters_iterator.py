import unittest

from authordoc.iterators.chapters_iterator import ChaptersIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.part_cell import PartCell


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
