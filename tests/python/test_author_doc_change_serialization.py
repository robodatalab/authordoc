import unittest

from parameterized import parameterized

from authordoc import diff
from authordoc.storydoc import cells

EVERY_KIND_OF_CHANGE = [
    (
        "cell_added",
        diff.CellAdded,
        diff.CellAdded(1, cells.MarkdownCell("She saw the door.", False, "c1")),
        '{"change":"cell_added","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."}',
    ),
    (
        "cell_removed",
        diff.CellRemoved,
        diff.CellRemoved(1, cells.MarkdownCell("She saw the door.", False, "c1")),
        '{"change":"cell_removed","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."}',
    ),
    (
        "cells_moved",
        diff.CellsMoved,
        diff.CellsMoved(["c1", "c2"], ["c2", "c1"]),
        '{"change":"cells_moved","cell_ids_before":["c1","c2"],"cell_ids_after":["c2","c1"]}',
    ),
    (
        "cell_header_changed",
        diff.CellHeaderChanged,
        diff.CellHeaderChanged(cells.ChapterCell("One", "", False, "c0"), cells.ChapterCell("Two", "", True, "c0")),
        '{"change":"cell_header_changed",'
        '"header_before":"<!-- cell: chapter id=\\"c0\\" title=\\"One\\" -->",'
        '"header_after":"<!-- cell: chapter id=\\"c0\\" title=\\"Two\\" folded=\\"true\\" -->"}',
    ),
    (
        "cell_text_changed",
        diff.CellTextChanged,
        diff.CellTextChanged("c1", 4, "saw", "opened"),
        '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":"saw","text_written":"opened"}',
    ),
]


class SerializedChange(unittest.TestCase):
    @parameterized.expand(EVERY_KIND_OF_CHANGE)
    def test_is_written_as_json(
        self, _, _change_type: type[diff.AuthorDocChange], change: diff.AuthorDocChange, text: str
    ) -> None:
        serialized_text = change.serialize()

        self.assertEqual(serialized_text, text)

    @parameterized.expand(EVERY_KIND_OF_CHANGE)
    def test_is_read_back_as_the_change_it_was_written_from(
        self, _, change_type: type[diff.AuthorDocChange], change: diff.AuthorDocChange, text: str
    ) -> None:
        deserialized_change = change_type.deserialize(text)

        self.assertEqual(deserialized_change, change)

    @parameterized.expand(EVERY_KIND_OF_CHANGE)
    def test_is_not_read_from_the_text_of_another_kind_of_change(
        self, _, change_type: type[diff.AuthorDocChange], _change: diff.AuthorDocChange, _text: str
    ) -> None:
        with self.assertRaises(ValueError):
            change_type.deserialize('{"change":"cell_split"}')

    @parameterized.expand(EVERY_KIND_OF_CHANGE)
    def test_is_not_read_from_text_that_is_not_json(
        self, _, change_type: type[diff.AuthorDocChange], _change: diff.AuthorDocChange, _text: str
    ) -> None:
        with self.assertRaises(ValueError):
            change_type.deserialize("She saw the door.")

    @parameterized.expand(EVERY_KIND_OF_CHANGE)
    def test_is_not_read_from_json_that_is_not_an_object(
        self, _, change_type: type[diff.AuthorDocChange], _change: diff.AuthorDocChange, _text: str
    ) -> None:
        with self.assertRaises(ValueError):
            change_type.deserialize("null")

    @parameterized.expand(
        [
            ("cell_added_without_its_fields", diff.CellAdded, '{"change":"cell_added"}'),
            ("cell_removed_without_its_fields", diff.CellRemoved, '{"change":"cell_removed"}'),
            ("cells_moved_without_its_fields", diff.CellsMoved, '{"change":"cells_moved"}'),
            ("cell_header_changed_without_its_fields", diff.CellHeaderChanged, '{"change":"cell_header_changed"}'),
            ("cell_text_changed_without_its_fields", diff.CellTextChanged, '{"change":"cell_text_changed"}'),
            (
                "cell_added_at_an_index_that_is_not_a_number",
                diff.CellAdded,
                '{"change":"cell_added","cell_index":"1","cell":"<!-- cell: markdown id=\\"c1\\" -->"}',
            ),
            (
                "cell_added_with_a_cell_that_is_not_written_as_a_cell",
                diff.CellAdded,
                '{"change":"cell_added","cell_index":1,"cell":"She saw the door."}',
            ),
            (
                "cell_removed_at_an_index_that_is_not_a_number",
                diff.CellRemoved,
                '{"change":"cell_removed","cell_index":"1","cell":"<!-- cell: markdown id=\\"c1\\" -->"}',
            ),
            (
                "cell_removed_with_a_cell_that_is_not_written_as_a_cell",
                diff.CellRemoved,
                '{"change":"cell_removed","cell_index":1,"cell":"She saw the door."}',
            ),
            (
                "cells_moved_with_cell_ids_that_are_not_a_list",
                diff.CellsMoved,
                '{"change":"cells_moved","cell_ids_before":"c1","cell_ids_after":"c1"}',
            ),
            (
                "cells_moved_with_cell_ids_that_are_not_text",
                diff.CellsMoved,
                '{"change":"cells_moved","cell_ids_before":[1],"cell_ids_after":[1]}',
            ),
            (
                "cell_header_changed_with_headers_that_are_not_written_as_cells",
                diff.CellHeaderChanged,
                '{"change":"cell_header_changed","header_before":"One","header_after":"Two"}',
            ),
            (
                "cell_text_changed_from_a_character_that_is_not_a_number",
                diff.CellTextChanged,
                '{"change":"cell_text_changed","cell_id":"c1","from_character":"four","text_removed":"saw","text_written":"opened"}',
            ),
            (
                "cell_text_changed_with_text_that_is_not_text",
                diff.CellTextChanged,
                '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":null,"text_written":[]}',
            ),
        ]
    )
    def test_is_not_read_from_text_that_does_not_define_it(
        self, _, change_type: type[diff.AuthorDocChange], text: str
    ) -> None:
        with self.assertRaises(ValueError):
            change_type.deserialize(text)

    def test_writes_characters_outside_ascii_as_they_are(self) -> None:
        cell_text_changed = diff.CellTextChanged("c1", 0, "", "“Zażółć” — 雪")

        text = cell_text_changed.serialize()

        self.assertEqual(
            text,
            '{"change":"cell_text_changed","cell_id":"c1","from_character":0,"text_removed":"","text_written":"“Zażółć” — 雪"}',
        )

    def test_keeps_the_suggestion_of_its_cell(self) -> None:
        markdown = cells.MarkdownCell("She saw the door.", False, "c1")
        markdown.start_suggestion()
        markdown.set_markdown_text("She saw the open door.")
        cell_added = diff.CellAdded(0, markdown)
        text = cell_added.serialize()

        deserialized_cell_added = diff.CellAdded.deserialize(text)

        deserialized_cell = deserialized_cell_added.cell
        deserialized_cell.reject_suggestion()
        self.assertEqual(deserialized_cell.serialize(), '<!-- cell: markdown id="c1" -->\n\nShe saw the door.')
