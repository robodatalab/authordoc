import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc import diff
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class SuggestionOfASerializedCell(unittest.TestCase):
    def test_is_written_into_the_marker_of_the_cell_as_the_cell_it_started_from(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")

        text = markdown.serialize()

        self.assertEqual(
            text,
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n'
            "\n"
            "She saw the open door.",
        )

    def test_is_not_written_once_accepted(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        markdown.accept_suggestion()

        text = markdown.serialize()

        self.assertEqual(text, '<!-- cell: markdown id="c1" -->\n\nShe saw the open door.')

    def test_is_on_again_once_the_cell_is_read_back(self) -> None:
        text = (
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n'
            "\n"
            "She saw the open door."
        )

        markdown = cells.MarkdownCell.deserialize(text)

        self.assertEqual([markdown.has_suggestion(), markdown.markdown_text], [True, "She saw the open door."])

    def test_undoes_the_changes_of_a_cell_read_back_once_rejected(self) -> None:
        text = (
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n'
            "\n"
            "She saw the open door."
        )
        markdown = cells.MarkdownCell.deserialize(text)

        markdown.reject_suggestion()

        self.assertEqual([markdown.markdown_text, markdown.has_suggestion()], ["She saw the door.", False])

    def test_is_written_back_as_it_was_read(self) -> None:
        text = (
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n'
            "\n"
            "She saw the open door."
        )
        markdown = cells.MarkdownCell.deserialize(text)

        written_text = markdown.serialize()

        self.assertEqual(written_text, text)

    def test_is_written_on_one_line_when_the_cell_holds_a_line_separator(self) -> None:
        markdown = cells.MarkdownCell("One.\u2028Two.", False, "c1")
        markdown.start_suggestion()

        text = markdown.serialize()

        self.assertEqual(
            text,
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nOne.\\u2028Two." -->\n'
            "\n"
            "One.\u2028Two.",
        )

    def test_gives_back_a_line_separator_once_read_back_and_rejected(self) -> None:
        text = (
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nOne.\\u2028Two." -->\n'
            "\n"
            "Three."
        )
        markdown = cells.MarkdownCell.deserialize(text)

        markdown.reject_suggestion()

        self.assertEqual(markdown.markdown_text, "One.\u2028Two.")

    def test_gives_back_a_backslash_before_a_u_as_it_was(self) -> None:
        markdown = cells.MarkdownCell("One.\\u2028Two.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("Three.")
        text = markdown.serialize()
        read_markdown = cells.MarkdownCell.deserialize(text)

        read_markdown.reject_suggestion()

        self.assertEqual(read_markdown.markdown_text, "One.\\u2028Two.")

    def test_is_not_among_the_attributes_of_a_cell_of_an_unknown_kind(self) -> None:
        text = (
            '<!-- cell: epigraph id="c1" attribution="Anon" suggestion="<!-- cell: epigraph id=\\"c1\\" --\\>" -->\n'
            "\n"
            "A line of verse."
        )

        unknown = cells.UnknownCell.deserialize(text)

        self.assertEqual(dict(unknown.attrs), {"attribution": "Anon"})

    def test_stays_on_in_a_document_that_is_written_and_read_back(self) -> None:
        document = storydoc.Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        markdown = document.cell_with_id("c1")
        assert isinstance(markdown, cells.MarkdownCell)
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        document_text = document.serialize()

        read_document = storydoc.Document.deserialize(document_text)

        read_markdown = read_document.cell_with_id("c1")
        assert isinstance(read_markdown, cells.MarkdownCell)
        read_markdown.reject_suggestion()
        self.assertEqual(read_document.serialize(), '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')

    def test_is_given_to_a_document_by_the_difference_from_it_to_a_document_that_has_one(self) -> None:
        document = storydoc.Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        new_document = document.clone()
        markdown = new_document.cell_with_id("c1")
        assert isinstance(markdown, cells.MarkdownCell)
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        document_diff = diff.AuthorDocDiff.diff(document, new_document)

        changed_document = document_diff.apply(document)

        changed_markdown = changed_document.cell_with_id("c1")
        assert isinstance(changed_markdown, cells.MarkdownCell)
        self.assertEqual(
            [changed_markdown.has_suggestion(), changed_markdown.markdown_text],
            [True, "She saw the open door."],
        )

    def test_is_taken_off_a_document_by_the_inverted_difference(self) -> None:
        document = storydoc.Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        new_document = document.clone()
        markdown = new_document.cell_with_id("c1")
        assert isinstance(markdown, cells.MarkdownCell)
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        document_diff = diff.AuthorDocDiff.diff(document, new_document)
        inverted_diff = document_diff.invert()

        restored_document = inverted_diff.apply(new_document)

        self.assertEqual(restored_document.serialize(), '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')

    @parameterized.expand(
        [
            ("about", cells.AboutCell(), lambda about: about.set_authors_bio("New text.")),
            ("blurb", cells.BlurbCell(), lambda blurb: blurb.set_blurb_text("New text.")),
            ("chapter", cells.ChapterCell("Bell"), lambda chapter: chapter.set_chapter_text("New text.")),
            ("character", cells.CharacterCell("Varn"), lambda character: character.set_backstory("New text.")),
            ("disclaimer", cells.DisclaimerCell("Note"), lambda disclaimer: disclaimer.set_disclaimer_text("New text.")),
            ("divider", cells.DividerCell(), lambda divider: divider.set_divider_text("New text.")),
            ("image", cells.ImageCell("cover.jpg"), lambda image: image.set_image_text("New text.")),
            ("markdown", cells.MarkdownCell(), lambda markdown: markdown.set_markdown_text("New text.")),
            ("note", cells.NoteCell(), lambda note: note.set_note_text("New text.")),
            ("part", cells.PartCell("Book One"), lambda part: part.set_part_text("New text.")),
            ("place", cells.PlaceCell("Hollowmere"), lambda place: place.set_description("New text.")),
            ("plot", cells.PlotCell("The door"), lambda plot: plot.set_overview("New text.")),
            ("recap", cells.RecapCell("one.author"), lambda recap: recap.set_recap_text("New text.")),
            ("salient_concept", cells.SalientConceptCell("Bell"), lambda concept: concept.set_description("New text.")),
            ("table_of_contents", cells.TableOfContentsCell(), lambda contents: contents.set_table_of_contents_text("New text.")),
            ("title_page", cells.TitlePageCell("The Door"), lambda title_page: title_page.set_title_page_text("New text.")),
            ("unknown", cells.UnknownCell("epigraph"), lambda unknown: unknown.set_body_text("New text.")),
        ]
    )
    def test_undoes_the_changes_of_every_kind_of_cell_read_back_once_rejected(
        self, _, suggested_cell: cell.Cell, change: Callable[[cell.Cell], None]
    ) -> None:
        text_before = suggested_cell.serialize()
        suggested_cell.start_suggestion()
        change(suggested_cell)
        suggested_text = suggested_cell.serialize()
        read_document = storydoc.Document.deserialize(suggested_text)
        (read_cell,) = read_document.cells

        read_cell.reject_suggestion()

        self.assertEqual([read_cell.serialize(), read_cell.has_suggestion()], [text_before, False])
