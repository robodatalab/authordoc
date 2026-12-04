import { describe, expect, it } from "vitest";

import type { AuthorDocChange } from "../../typescript/diff";
import {
    CellAdded,
    CellHeaderChanged,
    CellRemoved,
    CellTextChanged,
    CellsMoved,
} from "../../typescript/diff";
import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";

const EVERY_KIND_OF_CHANGE: [string, { deserialize(text: string): AuthorDocChange }, AuthorDocChange, string][] = [
    [
        "cell added",
        CellAdded,
        new CellAdded(1, new MarkdownCell("She saw the door.", false, "c1")),
        '{"change":"cell_added","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."}',
    ],
    [
        "cell removed",
        CellRemoved,
        new CellRemoved(1, new MarkdownCell("She saw the door.", false, "c1")),
        '{"change":"cell_removed","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."}',
    ],
    [
        "cells moved",
        CellsMoved,
        new CellsMoved(["c1", "c2"], ["c2", "c1"]),
        '{"change":"cells_moved","cell_ids_before":["c1","c2"],"cell_ids_after":["c2","c1"]}',
    ],
    [
        "cell header changed",
        CellHeaderChanged,
        new CellHeaderChanged(new ChapterCell("One", "", false, "c0"), new ChapterCell("Two", "", true, "c0")),
        '{"change":"cell_header_changed",' +
            '"header_before":"<!-- cell: chapter id=\\"c0\\" title=\\"One\\" -->",' +
            '"header_after":"<!-- cell: chapter id=\\"c0\\" title=\\"Two\\" folded=\\"true\\" -->"}',
    ],
    [
        "cell text changed",
        CellTextChanged,
        new CellTextChanged("c1", 4, "saw", "opened"),
        '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":"saw","text_written":"opened"}',
    ],
];

describe("a serialized change", () => {
    it.each(EVERY_KIND_OF_CHANGE)("is written as json: %s", (_, _changeType, change, text) => {
        const serializedText = change.serialize();

        expect(serializedText).toBe(text);
    });

    it.each(EVERY_KIND_OF_CHANGE)(
        "is read back as the change it was written from: %s",
        (_, changeType, change, text) => {
            const deserializedChange = changeType.deserialize(text);

            expect(deserializedChange).toStrictEqual(change);
        },
    );

    it.each(EVERY_KIND_OF_CHANGE)("is not read from the text of another kind of change: %s", (_, changeType) => {
        expect(() => changeType.deserialize('{"change":"cell_split"}')).toThrow();
    });

    it.each(EVERY_KIND_OF_CHANGE)("is not read from text that is not json: %s", (_, changeType) => {
        expect(() => changeType.deserialize("She saw the door.")).toThrow();
    });

    it.each(EVERY_KIND_OF_CHANGE)("is not read from json that is not an object: %s", (_, changeType) => {
        expect(() => changeType.deserialize("null")).toThrow();
    });

    it.each<[string, { deserialize(text: string): AuthorDocChange }, string]>([
        ["cell added without its fields", CellAdded, '{"change":"cell_added"}'],
        ["cell removed without its fields", CellRemoved, '{"change":"cell_removed"}'],
        ["cells moved without its fields", CellsMoved, '{"change":"cells_moved"}'],
        ["cell header changed without its fields", CellHeaderChanged, '{"change":"cell_header_changed"}'],
        ["cell text changed without its fields", CellTextChanged, '{"change":"cell_text_changed"}'],
        [
            "cell added at an index that is not a number",
            CellAdded,
            '{"change":"cell_added","cell_index":"1","cell":"<!-- cell: markdown id=\\"c1\\" -->"}',
        ],
        [
            "cell added with a cell that is not written as a cell",
            CellAdded,
            '{"change":"cell_added","cell_index":1,"cell":"She saw the door."}',
        ],
        [
            "cell removed at an index that is not a number",
            CellRemoved,
            '{"change":"cell_removed","cell_index":"1","cell":"<!-- cell: markdown id=\\"c1\\" -->"}',
        ],
        [
            "cell removed with a cell that is not written as a cell",
            CellRemoved,
            '{"change":"cell_removed","cell_index":1,"cell":"She saw the door."}',
        ],
        [
            "cells moved with cell ids that are not a list",
            CellsMoved,
            '{"change":"cells_moved","cell_ids_before":"c1","cell_ids_after":"c1"}',
        ],
        [
            "cells moved with cell ids that are not text",
            CellsMoved,
            '{"change":"cells_moved","cell_ids_before":[1],"cell_ids_after":[1]}',
        ],
        [
            "cell header changed with headers that are not written as cells",
            CellHeaderChanged,
            '{"change":"cell_header_changed","header_before":"One","header_after":"Two"}',
        ],
        [
            "cell text changed from a character that is not a number",
            CellTextChanged,
            '{"change":"cell_text_changed","cell_id":"c1","from_character":"four","text_removed":"saw","text_written":"opened"}',
        ],
        [
            "cell text changed with text that is not text",
            CellTextChanged,
            '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":null,"text_written":[]}',
        ],
    ])("is not read from text that does not define it: %s", (_, changeType, text) => {
        expect(() => changeType.deserialize(text)).toThrow();
    });

    it("writes characters outside ascii as they are", () => {
        const cellTextChanged = new CellTextChanged("c1", 0, "", "“Zażółć” — 雪");

        const text = cellTextChanged.serialize();

        expect(text).toBe(
            '{"change":"cell_text_changed","cell_id":"c1","from_character":0,"text_removed":"","text_written":"“Zażółć” — 雪"}',
        );
    });

    it("keeps the suggestion of its cell", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        const cellAdded = new CellAdded(0, markdown);
        const text = cellAdded.serialize();

        const deserializedCellAdded = CellAdded.deserialize(text);

        const deserializedCell = deserializedCellAdded.cell;
        deserializedCell.rejectSuggestion();
        expect(deserializedCell.serialize()).toBe('<!-- cell: markdown id="c1" -->\n\nShe saw the door.');
    });
});
