import unittest

from authordoc.iterators.prose_cells_iterator import ProseCellsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.table_of_contents_cell import TableOfContentsCell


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
            [cell.markdown_text for cell in ProseCellsIterator(document)],
            ["The lantern had gone out.", "The door stood open."],
        )
