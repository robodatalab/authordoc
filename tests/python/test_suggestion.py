import unittest

from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.markdown_cell import MarkdownCell
from authordoc.diff import AuthorDocDiff, CellHeaderChanged, CellRemoved, CellTextChanged
from authordoc.storydoc.storydoc import Document

WITH_A_SUGGESTION = (
    '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n'
    '<!-- suggestion: id="c1" -->\n'
    '<!-- change: text from="16" removed="" written=" at last" -->\n\n'
    '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n'
)

THE_CHAPTER_BEFORE = '<!-- cell: chapter id="h1" title="Bell" -->\n\nThe bell rings.\n'

THE_CHAPTER_AFTER = '<!-- cell: chapter id="h1" title="The bell tolls" folded="true" -->\n\nThe bell tolls at night.\n'


class SuggestionInADocument(unittest.TestCase):
    def test_is_read_after_the_cell_it_patches_leaving_the_cells_as_they_are(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)

        [suggestion] = document.suggestions

        self.assertEqual(
            [[cell.serialize() for cell in document.cells], suggestion.cell_id],
            [
                [
                    '<!-- cell: markdown id="c1" -->\n\nShe saw the door.',
                    '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.',
                ],
                "c1",
            ],
        )

    def test_carries_a_diff_that_patches_its_cell(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)
        suggestion = document.suggestion_for("c1")
        assert suggestion is not None

        diff_of_the_suggestion = AuthorDocDiff.from_suggestion(suggestion)
        patched = diff_of_the_suggestion.apply(document)

        patched_cell = patched.cell_with_id("c1")
        assert patched_cell is not None
        patched_cell_text = patched_cell.serialize()
        self.assertEqual(patched_cell_text, '<!-- cell: markdown id="c1" -->\n\nShe saw the door at last.')

    def test_is_written_back_as_it_was_read(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)

        self.assertEqual(document.serialize(), WITH_A_SUGGESTION)

    def test_is_written_back_by_the_deprecated_text_too_until_it_is_retired(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)

        with self.assertWarns(DeprecationWarning):
            text = document.text

        self.assertEqual(text, WITH_A_SUGGESTION)

    def test_keeps_every_change_of_the_diff_the_diff_tool_gives_through_writing_and_reading_back(self) -> None:
        before = Document.deserialize(THE_CHAPTER_BEFORE)
        after = Document.deserialize(THE_CHAPTER_AFTER)
        diff = AuthorDocDiff.diff(before, after)
        suggestion_made = diff.to_suggestion("h1")
        before.set_suggestion(suggestion_made)

        read_back = Document.deserialize(before.serialize())
        suggestion = read_back.suggestion_for("h1")
        assert suggestion is not None
        diff_of_the_suggestion = AuthorDocDiff.from_suggestion(suggestion)
        patched = diff_of_the_suggestion.apply(read_back)
        patched_written = Document.from_cells(patched.cells).serialize()

        self.assertEqual(patched_written, THE_CHAPTER_AFTER)

    def test_is_refused_for_a_cell_the_document_does_not_have_when_added_to_it(self) -> None:
        document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        empty_diff = AuthorDocDiff([])
        suggestion = empty_diff.to_suggestion("c9")

        with self.assertRaises(ValueError) as refused:
            document.set_suggestion(suggestion)

        self.assertEqual(str(refused.exception), "The suggestion is for cell c9, which the document does not have")

    def test_is_refused_for_a_cell_the_document_does_not_have_when_the_document_is_built_with_it(self) -> None:
        document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
        empty_diff = AuthorDocDiff([])
        suggestion = empty_diff.to_suggestion("c9")

        with self.assertRaises(ValueError) as refused:
            Document.from_cells(document.cells, None, [suggestion])

        self.assertEqual(str(refused.exception), "The suggestion is for cell c9, which the document does not have")

    def test_is_refused_for_a_cell_the_document_does_not_have_when_read(self) -> None:
        text = (
            '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n'
            '<!-- suggestion: id="c9" -->\n'
            '<!-- change: text from="0" removed="" written="He heard the bell." -->\n'
        )

        with self.assertRaises(ValueError) as refused:
            Document.deserialize(text)

        self.assertEqual(str(refused.exception), "The suggestion is for cell c9, which the document does not have")

    def test_is_one_per_cell_a_new_one_for_a_cell_taking_the_place_of_the_one_before(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)
        empty_diff = AuthorDocDiff([])

        suggestion = empty_diff.to_suggestion("c1")

        document.set_suggestion(suggestion)

        self.assertEqual(document.suggestions, [empty_diff.to_suggestion("c1")])

    def test_can_be_taken_off_its_cell(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)

        without_it = document.without_suggestion("c1")

        self.assertEqual(
            [without_it.suggestions, without_it.serialize()],
            [
                [],
                '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n'
                '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n',
            ],
        )

    def test_stays_with_the_document_while_its_cells_change(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)
        suggestion_before = document.suggestion_for("c1")
        he_heard_twice = MarkdownCell("He heard the bell twice.", False, "c2")

        document.set_cell(he_heard_twice)

        self.assertEqual(document.suggestion_for("c1"), suggestion_before)

    def test_deleting_a_cell_deletes_its_suggestion(self) -> None:
        document = Document.deserialize(WITH_A_SUGGESTION)
        she_saw, he_heard = document.cells
        she_saw_removed = CellRemoved(0, she_saw)
        removal = AuthorDocDiff([she_saw_removed])

        deleted_with_a_diff = removal.apply(document)
        document.set_cells([he_heard])

        self.assertEqual([document.suggestions, deleted_with_a_diff.suggestions], [[], []])


class SuggestionsDiff(unittest.TestCase):
    def test_is_the_diff_the_suggestion_was_made_of(self) -> None:
        diff = AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")])
        suggestion = diff.to_suggestion("c1")

        diff_of_the_suggestion = AuthorDocDiff.from_suggestion(suggestion)

        self.assertEqual([suggestion.cell_id, diff_of_the_suggestion], ["c1", diff])


class SuggestionAsAString(unittest.TestCase):
    def test_is_its_marker_followed_by_a_change_to_the_markdown_of_its_cell(self) -> None:
        suggestion = AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1")

        text = str(suggestion)

        self.assertEqual(
            text,
            '<!-- suggestion: id="c1" -->\n<!-- change: text from="16" removed="" written=" at last" -->\n',
        )

    def test_is_its_marker_followed_by_a_change_to_the_title_of_a_chapter(self) -> None:
        suggestion = AuthorDocDiff(
            [
                CellHeaderChanged(
                    ChapterCell("Bell", "", False, "h1"),
                    ChapterCell("The bell tolls", "", False, "h1"),
                )
            ]
        ).to_suggestion("h1")

        text = str(suggestion)

        self.assertEqual(
            text,
            '<!-- suggestion: id="h1" -->\n'
            '<!-- change: header kind="chapter" before-title="Bell" after-title="The bell tolls" -->\n',
        )

    def test_is_only_its_marker_when_it_changes_nothing(self) -> None:
        suggestion = AuthorDocDiff([]).to_suggestion("c1")

        text = str(suggestion)

        self.assertEqual(text, '<!-- suggestion: id="c1" -->\n')
