import unittest

from authordoc import diff
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class SerializedDiff(unittest.TestCase):
    def test_is_written_as_a_json_list_of_its_changes(self) -> None:
        document_diff = diff.AuthorDocDiff(
            [
                diff.CellsMoved(["c1", "c2"], ["c2", "c1"]),
                diff.CellTextChanged("c1", 4, "saw", "opened"),
            ]
        )

        text = document_diff.serialize()

        self.assertEqual(
            text,
            "["
            '{"change":"cells_moved","cell_ids_before":["c1","c2"],"cell_ids_after":["c2","c1"]},'
            '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":"saw","text_written":"opened"}'
            "]",
        )

    def test_is_read_back_with_every_kind_of_change_in_the_order_they_were_written(self) -> None:
        text = (
            "["
            '{"change":"cell_removed","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."},'
            '{"change":"cells_moved","cell_ids_before":["c0","c2"],"cell_ids_after":["c2","c0"]},'
            '{"change":"cell_header_changed",'
            '"header_before":"<!-- cell: chapter id=\\"c0\\" title=\\"One\\" -->",'
            '"header_after":"<!-- cell: chapter id=\\"c0\\" title=\\"Two\\" -->"},'
            '{"change":"cell_text_changed","cell_id":"c2","from_character":9,"text_removed":"the","text_written":"a"},'
            '{"change":"cell_added","cell_index":2,"cell":"<!-- cell: markdown id=\\"c3\\" -->\\n\\nShe waited."}'
            "]"
        )

        document_diff = diff.AuthorDocDiff.deserialize(text)

        self.assertEqual(
            document_diff.changes,
            [
                diff.CellRemoved(1, cells.MarkdownCell("She saw the door.", False, "c1")),
                diff.CellsMoved(["c0", "c2"], ["c2", "c0"]),
                diff.CellHeaderChanged(cells.ChapterCell("One", "", False, "c0"), cells.ChapterCell("Two", "", False, "c0")),
                diff.CellTextChanged("c2", 9, "the", "a"),
                diff.CellAdded(2, cells.MarkdownCell("She waited.", False, "c3")),
            ],
        )

    def test_turns_one_document_into_the_other_once_read_back(self) -> None:
        document = storydoc.Document.deserialize(
            '<!-- cell: chapter id="c0" title="One" -->\n'
            "\n"
            '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n'
            "\n"
            '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n'
        )
        new_document = storydoc.Document.deserialize(
            '<!-- cell: note id="c2" -->\n\nHe heard a bell.\n'
            "\n"
            '<!-- cell: chapter id="c0" title="Two" folded="true" -->\n'
            "\n"
            '<!-- cell: markdown id="c3" -->\n\nShe waited.\n'
        )
        document_diff = diff.AuthorDocDiff.diff(document, new_document)
        text = document_diff.serialize()

        deserialized_diff = diff.AuthorDocDiff.deserialize(text)

        changed_document = deserialized_diff.apply(document)
        self.assertEqual(changed_document.serialize(), new_document.serialize())

    def test_that_says_nothing_is_written_as_an_empty_list(self) -> None:
        document_diff = diff.AuthorDocDiff([])

        text = document_diff.serialize()

        self.assertEqual(text, "[]")

    def test_read_from_an_empty_list_says_nothing(self) -> None:
        document_diff = diff.AuthorDocDiff.deserialize("[]")

        self.assertTrue(document_diff.is_empty())

    def test_is_not_read_from_a_change_of_an_unknown_kind(self) -> None:
        with self.assertRaises(ValueError):
            diff.AuthorDocDiff.deserialize('[{"change":"cell_split"}]')

    def test_is_not_read_from_json_that_is_not_a_list(self) -> None:
        with self.assertRaises(ValueError):
            diff.AuthorDocDiff.deserialize("{}")

    def test_is_not_read_from_a_list_of_things_that_are_not_changes(self) -> None:
        with self.assertRaises(ValueError):
            diff.AuthorDocDiff.deserialize("[3]")

    def test_is_not_read_when_one_of_its_changes_does_not_define_a_change(self) -> None:
        with self.assertRaises(ValueError):
            diff.AuthorDocDiff.deserialize('[{"change":"cell_text_changed"}]')

    def test_writes_characters_outside_ascii_as_they_are(self) -> None:
        document_diff = diff.AuthorDocDiff([diff.CellTextChanged("c1", 0, "", "“Zażółć” — 雪")])

        text = document_diff.serialize()

        self.assertEqual(
            text,
            '[{"change":"cell_text_changed","cell_id":"c1","from_character":0,"text_removed":"","text_written":"“Zażółć” — 雪"}]',
        )
