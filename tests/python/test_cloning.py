import unittest

from authordoc import diff
from authordoc.iterators import plots_iterator
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc

THE_STORY = (
    '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n'
    '<!-- suggestion: id="c1" -->\n'
    '<!-- change: text from="16" removed="" written=" at last" -->\n\n'
    '<!-- cell: plot id="p1" title="The door" -->\n\n'
    '<ol title="She finds the door.">\n'
    '<li id="e1">She sees it.</li>\n'
    "</ol>\n"
)


class CloneOfADocument(unittest.TestCase):
    def test_is_written_as_the_document_is(self) -> None:
        document = storydoc.Document.deserialize(THE_STORY)

        cloned_document = document.clone()

        self.assertEqual(cloned_document.serialize(), THE_STORY)

    def test_stays_as_it_was_when_a_cell_of_the_document_changes(self) -> None:
        document = storydoc.Document.deserialize(THE_STORY)
        cloned_document = document.clone()
        she_saw = document.cell_with_id("c1")
        assert isinstance(she_saw, cells.MarkdownCell)

        she_saw.set_markdown_text("She saw the open door.")

        self.assertEqual(cloned_document.serialize(), THE_STORY)

    def test_stays_as_it_was_when_an_event_of_a_plot_of_the_document_changes(self) -> None:
        document = storydoc.Document.deserialize(THE_STORY)
        cloned_document = document.clone()
        (plot,) = plots_iterator.PlotsIterator(document)
        (event,) = plot.nodes

        event.set_summary("She opens it.")

        self.assertEqual(cloned_document.serialize(), THE_STORY)

    def test_stays_as_it_was_when_the_cells_of_the_document_are_replaced(self) -> None:
        document = storydoc.Document.deserialize(THE_STORY)
        cloned_document = document.clone()

        document.set_cells([])

        self.assertEqual(cloned_document.serialize(), THE_STORY)

    def test_differs_from_the_document_by_the_changes_made_to_it(self) -> None:
        document = storydoc.Document.deserialize(THE_STORY)
        cloned_document = document.clone()
        she_saw = cloned_document.cell_with_id("c1")
        assert isinstance(she_saw, cells.MarkdownCell)
        she_saw.set_markdown_text("She saw the open door.")

        document_diff = diff.AuthorDocDiff.diff(document, cloned_document)

        text_changed = diff.CellTextChanged("c1", 12, "", "open ")
        self.assertEqual(document_diff, diff.AuthorDocDiff([text_changed]))
