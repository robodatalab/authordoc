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
