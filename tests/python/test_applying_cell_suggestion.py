import unittest

from authordoc.storydoc.cells.chapter_cell import ChapterCell
from authordoc.storydoc.cells.character_cell import CharacterCell
from authordoc.diff import AuthorDocDiff, CellHeaderChanged, CellSuggestionChanged, CellTextChanged
from authordoc.storydoc.storydoc import Document


class CellSuggestionChangedInADocument(unittest.TestCase):
    def test_survives_being_serialized_and_deserialized(self) -> None:
        suggestion_before = AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1")
        suggestion_after = AuthorDocDiff([CellTextChanged("c1", 16, "", ' "at last"\nslowly')]).to_suggestion("c1")
        change = CellSuggestionChanged("c1", suggestion_before, suggestion_after)

        text = change.serialize()
        deserialized = CellSuggestionChanged.deserialize(text, "c1")

        self.assertEqual(deserialized, change)

    def test_survives_being_serialized_and_deserialized_without_a_suggestion_before(self) -> None:
        suggestion_after = AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1")
        change = CellSuggestionChanged("c1", None, suggestion_after)

        text = change.serialize()
        deserialized = CellSuggestionChanged.deserialize(text, "c1")

        self.assertEqual(deserialized, change)

    def test_is_carried_by_a_suggestion(self) -> None:
        suggestion_after = AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1")
        diff = AuthorDocDiff([CellSuggestionChanged("c1", None, suggestion_after)])

        suggestion = diff.to_suggestion("c1")
        diff_read_back = AuthorDocDiff.from_suggestion(suggestion)

        self.assertEqual(diff_read_back, diff)

    def test_changes_the_suggestion_for_the_markdown_of_a_cell(self) -> None:
        document = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "c1",
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1"),
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last, slowly")]).to_suggestion("c1"),
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        changed_text = changed_document.serialize()

        self.assertEqual(
            changed_text,
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last, slowly" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n",
        )

    def test_changes_the_suggestion_for_the_title_of_a_chapter(self) -> None:
        document = Document.deserialize(
            '<!-- cell: chapter id="h1" title="Bell" -->\n'
            "\n"
            "The bell rings.\n"
            "\n"
            '<!-- suggestion: id="h1" -->\n'
            '<!-- change: header kind="chapter" before-title="Bell" after-title="The bell tolls" -->\n'
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "h1",
                    AuthorDocDiff(
                        [
                            CellHeaderChanged(
                                ChapterCell("Bell", "", False, "h1"),
                                ChapterCell("The bell tolls", "", False, "h1"),
                            )
                        ]
                    ).to_suggestion("h1"),
                    AuthorDocDiff(
                        [
                            CellHeaderChanged(
                                ChapterCell("Bell", "", False, "h1"),
                                ChapterCell("Night bell", "", False, "h1"),
                            )
                        ]
                    ).to_suggestion("h1"),
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        changed_text = changed_document.serialize()

        self.assertEqual(
            changed_text,
            '<!-- cell: chapter id="h1" title="Bell" -->\n'
            "\n"
            "The bell rings.\n"
            "\n"
            '<!-- suggestion: id="h1" -->\n'
            '<!-- change: header kind="chapter" before-title="Bell" after-title="Night bell" -->\n',
        )

    def test_changes_the_suggestion_for_the_title_of_a_character(self) -> None:
        document = Document.deserialize(
            '<!-- cell: character id="v1" title="Varn" -->\n'
            "\n"
            "A quiet man.\n"
            "\n"
            '<!-- suggestion: id="v1" -->\n'
            '<!-- change: header kind="character" before-title="Varn" after-title="Varn the Quiet" -->\n'
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "v1",
                    AuthorDocDiff(
                        [
                            CellHeaderChanged(
                                CharacterCell("Varn", "", False, "v1"),
                                CharacterCell("Varn the Quiet", "", False, "v1"),
                            )
                        ]
                    ).to_suggestion("v1"),
                    AuthorDocDiff(
                        [
                            CellHeaderChanged(
                                CharacterCell("Varn", "", False, "v1"),
                                CharacterCell("Varn of the Hill", "", False, "v1"),
                            )
                        ]
                    ).to_suggestion("v1"),
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        changed_text = changed_document.serialize()

        self.assertEqual(
            changed_text,
            '<!-- cell: character id="v1" title="Varn" -->\n'
            "\n"
            "A quiet man.\n"
            "\n"
            '<!-- suggestion: id="v1" -->\n'
            '<!-- change: header kind="character" before-title="Varn" after-title="Varn of the Hill" -->\n',
        )

    def test_adds_a_suggestion_for_a_cell_that_has_none(self) -> None:
        document = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "c1",
                    None,
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1"),
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        changed_text = changed_document.serialize()

        self.assertEqual(
            changed_text,
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n",
        )

    def test_removes_the_suggestion_for_a_cell(self) -> None:
        document = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "c1",
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1"),
                    None,
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        changed_text = changed_document.serialize()

        self.assertEqual(
            changed_text,
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n",
        )

    def test_puts_the_suggestion_back_as_it_was_when_inverted(self) -> None:
        document = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        diff = AuthorDocDiff(
            [
                CellSuggestionChanged(
                    "c1",
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1"),
                    AuthorDocDiff([CellTextChanged("c1", 16, "", " at last, slowly")]).to_suggestion("c1"),
                )
            ]
        )

        changed_document = diff.apply_the_diff(document)
        inverse_diff = diff.invert()
        restored_document = inverse_diff.apply_the_diff(changed_document)
        restored_text = restored_document.serialize()

        self.assertEqual(
            restored_text,
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n",
        )


class TheChangeToTheSuggestionsBetweenTwoDocuments(unittest.TestCase):
    def test_is_a_change_to_the_suggestion_when_only_the_suggestion_changed(self) -> None:
        document_before = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        document_after = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last, slowly" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )

        diff = AuthorDocDiff.diff(document_before, document_after)

        self.assertEqual(
            diff,
            AuthorDocDiff(
                [
                    CellSuggestionChanged(
                        "c1",
                        AuthorDocDiff([CellTextChanged("c1", 16, "", " at last")]).to_suggestion("c1"),
                        AuthorDocDiff([CellTextChanged("c1", 16, "", " at last, slowly")]).to_suggestion("c1"),
                    )
                ]
            ),
        )

    def test_brings_back_a_deleted_cell_with_its_suggestion_when_inverted(self) -> None:
        document_before = Document.deserialize(
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n"
        )
        document_after = Document.deserialize('<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n')

        diff = AuthorDocDiff.diff(document_before, document_after)
        inverse_diff = diff.invert()
        restored_document = inverse_diff.apply_the_diff(document_after)
        restored_text = restored_document.serialize()

        self.assertEqual(
            restored_text,
            '<!-- cell: markdown id="c1" -->\n'
            "\n"
            "She saw the door.\n"
            "\n"
            '<!-- suggestion: id="c1" -->\n'
            '<!-- change: text from="16" removed="" written=" at last" -->\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n'
            "\n"
            "He heard the bell.\n",
        )
