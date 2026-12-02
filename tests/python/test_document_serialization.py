import tempfile
import unittest
from pathlib import Path

from authordoc.storydoc import storydoc
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.divider_cell import DividerCell
from authordoc.storydoc.cells.image_cell import ImageCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.storydoc.cells.part_cell import PartCell
from authordoc.storydoc.cells.table_of_contents_cell import TableOfContentsCell


class Writing(unittest.TestCase):
    def test_a_cell_is_written_as_a_marker_and_its_text(self) -> None:
        written = Document.from_cells([MarkdownCell("Prose.", False, "m1")]).text
        self.assertEqual(written, '<!-- cell: markdown id="m1" -->\n\nProse.\n')

    def test_a_chapter_is_written_as_its_marker_alone(self) -> None:
        # A chapter names a place in the book; the prose under it is its own cell.
        written = Document.from_cells([ChapterCell("One", "", False, "c1")]).text
        self.assertEqual(written, '<!-- cell: chapter id="c1" title="One" -->\n')

    def test_a_part_is_written_as_its_marker_alone(self) -> None:
        # A part names a division of the story; the chapters under it are their
        # own cells, exactly as the prose under a chapter is.
        written = Document.from_cells([PartCell("Book One", "", False, "p1")]).text
        self.assertEqual(written, '<!-- cell: part id="p1" title="Book One" -->\n')

    def test_a_divider_is_written_as_its_marker_alone(self) -> None:
        # Where the author cuts the files, and nothing the reader ever meets.
        self.assertEqual(
            Document.from_cells([DividerCell("", False, "d1")]).text,
            '<!-- cell: divider id="d1" -->\n',
        )

    def test_a_divider_survives_the_round_trip(self) -> None:
        back = Document.from_cells([DividerCell()]).cells
        self.assertIsInstance(back[0], DividerCell)

    def test_a_cell_with_no_text_is_written_as_its_marker_alone(self) -> None:
        self.assertEqual(
            Document.from_cells([TableOfContentsCell("", False, "t1")]).text,
            '<!-- cell: contents id="t1" -->\n',
        )

    def test_an_unknown_kind_is_written_back_as_it_was_read(self) -> None:
        text = '<!-- cell: epigraph id="e1" attribution="Anon" -->\n\nA line.\n'
        self.assertEqual(Document.deserialize(text).text, text)

    def test_a_quote_in_an_attribute_is_escaped_on_the_way_out(self) -> None:
        written = Document.from_cells([ChapterCell('She said "no"')]).text
        self.assertIn('title="She said \\"no\\""', written)


class OnDisk(unittest.TestCase):
    def test_a_document_survives_being_saved_and_loaded(self) -> None:
        cells = [ImageCell("c.jpg"), ChapterCell("One")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"story{storydoc.EXTENSION}"
            Document.from_cells(cells, path).save()
            self.assertEqual(Document.load(path).cells, cells)
