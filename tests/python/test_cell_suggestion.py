import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class SuggestionOnACell(unittest.TestCase):
    def test_is_off_until_it_is_started(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")

        self.assertFalse(markdown.has_suggestion())

    def test_is_on_once_started(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")

        markdown.start_suggestion()

        self.assertTrue(markdown.has_suggestion())

    def test_keeps_the_changes_once_accepted(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")

        markdown.accept_suggestion()

        self.assertEqual([markdown.markdown_text, markdown.has_suggestion()], ["She saw the open door.", False])

    def test_undoes_the_changes_once_rejected(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        markdown.set_folded(True)

        markdown.reject_suggestion()

        self.assertEqual(
            [markdown.markdown_text, markdown.get_folded(), markdown.has_suggestion()],
            ["She saw the door.", False, False],
        )

    def test_goes_back_to_its_first_start_when_started_twice(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        markdown.start_suggestion()

        markdown.reject_suggestion()

        self.assertEqual(markdown.markdown_text, "She saw the door.")

    def test_changes_nothing_when_rejected_without_being_started(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.set_markdown_text("She saw the open door.")

        markdown.reject_suggestion()

        self.assertEqual(markdown.markdown_text, "She saw the open door.")

    def test_is_carried_by_a_clone_of_the_cell(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")

        cloned_markdown = markdown.clone()
        cloned_markdown.reject_suggestion()

        self.assertEqual(
            [cloned_markdown.markdown_text, markdown.markdown_text, markdown.has_suggestion()],
            ["She saw the door.", "She saw the open door.", True],
        )

    def test_is_carried_by_the_clone_of_a_document(self) -> None:
        document = storydoc.Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        markdown = document.cell_with_id("c1")
        assert isinstance(markdown, cells.MarkdownCell)
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")

        cloned_document = document.clone()

        cloned_markdown = cloned_document.cell_with_id("c1")
        assert isinstance(cloned_markdown, cells.MarkdownCell)
        self.assertEqual(
            [cloned_markdown.has_suggestion(), cloned_markdown.markdown_text],
            [True, "She saw the open door."],
        )

    def test_undoes_a_change_made_to_an_event_of_a_plot(self) -> None:
        event = cells.PlotNode("e1", None, "1.1", "", [], "She sees it.")
        plot = cells.PlotCell("The door", [event], [], "She finds the door.", False, "p1")
        plot.start_suggestion()
        (suggested_event,) = plot.nodes
        suggested_event.set_summary("She opens it.")

        plot.reject_suggestion()

        (event_after,) = plot.nodes
        self.assertEqual(event_after.summary, "She sees it.")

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
    def test_undoes_the_changes_of_every_kind_of_cell_once_rejected(
        self, _, suggested_cell: cell.Cell, change: Callable[[cell.Cell], None]
    ) -> None:
        text_before = suggested_cell.serialize()
        suggested_cell.start_suggestion()
        change(suggested_cell)

        suggested_cell.reject_suggestion()

        self.assertEqual([suggested_cell.serialize(), suggested_cell.has_suggestion()], [text_before, False])
