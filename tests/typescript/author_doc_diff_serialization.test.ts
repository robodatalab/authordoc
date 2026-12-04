import { describe, expect, it } from "vitest";

import {
    AuthorDocDiff,
    CellAdded,
    CellHeaderChanged,
    CellRemoved,
    CellTextChanged,
    CellsMoved,
} from "../../typescript/diff";
import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

describe("a serialized diff", () => {
    it("is written as a json list of its changes", () => {
        const documentDiff = new AuthorDocDiff([
            new CellsMoved(["c1", "c2"], ["c2", "c1"]),
            new CellTextChanged("c1", 4, "saw", "opened"),
        ]);

        const text = documentDiff.serialize();

        expect(text).toBe(
            "[" +
                '{"change":"cells_moved","cell_ids_before":["c1","c2"],"cell_ids_after":["c2","c1"]},' +
                '{"change":"cell_text_changed","cell_id":"c1","from_character":4,"text_removed":"saw","text_written":"opened"}' +
                "]",
        );
    });

    it("is read back with every kind of change in the order they were written", () => {
        const text =
            "[" +
            '{"change":"cell_removed","cell_index":1,"cell":"<!-- cell: markdown id=\\"c1\\" -->\\n\\nShe saw the door."},' +
            '{"change":"cells_moved","cell_ids_before":["c0","c2"],"cell_ids_after":["c2","c0"]},' +
            '{"change":"cell_header_changed",' +
            '"header_before":"<!-- cell: chapter id=\\"c0\\" title=\\"One\\" -->",' +
            '"header_after":"<!-- cell: chapter id=\\"c0\\" title=\\"Two\\" -->"},' +
            '{"change":"cell_text_changed","cell_id":"c2","from_character":9,"text_removed":"the","text_written":"a"},' +
            '{"change":"cell_added","cell_index":2,"cell":"<!-- cell: markdown id=\\"c3\\" -->\\n\\nShe waited."}' +
            "]";

        const documentDiff = AuthorDocDiff.deserialize(text);

        expect(documentDiff.changes).toStrictEqual([
            new CellRemoved(1, new MarkdownCell("She saw the door.", false, "c1")),
            new CellsMoved(["c0", "c2"], ["c2", "c0"]),
            new CellHeaderChanged(new ChapterCell("One", "", false, "c0"), new ChapterCell("Two", "", false, "c0")),
            new CellTextChanged("c2", 9, "the", "a"),
            new CellAdded(2, new MarkdownCell("She waited.", false, "c3")),
        ]);
    });

    it("turns one document into the other once read back", () => {
        const document = Document.deserialize(
            '<!-- cell: chapter id="c0" title="One" -->\n' +
                "\n" +
                '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n' +
                "\n" +
                '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n',
        );
        const newDocument = Document.deserialize(
            '<!-- cell: note id="c2" -->\n\nHe heard a bell.\n' +
                "\n" +
                '<!-- cell: chapter id="c0" title="Two" folded="true" -->\n' +
                "\n" +
                '<!-- cell: markdown id="c3" -->\n\nShe waited.\n',
        );
        const documentDiff = AuthorDocDiff.diff(document, newDocument);
        const text = documentDiff.serialize();

        const deserializedDiff = AuthorDocDiff.deserialize(text);

        const changedDocument = deserializedDiff.apply(document);
        expect(changedDocument.serialize()).toBe(newDocument.serialize());
    });

    it("that says nothing is written as an empty list", () => {
        const documentDiff = new AuthorDocDiff([]);

        const text = documentDiff.serialize();

        expect(text).toBe("[]");
    });

    it("read from an empty list says nothing", () => {
        const documentDiff = AuthorDocDiff.deserialize("[]");

        expect(documentDiff.isEmpty()).toBe(true);
    });

    it("is not read from a change of an unknown kind", () => {
        expect(() => AuthorDocDiff.deserialize('[{"change":"cell_split"}]')).toThrow();
    });

    it("is not read from json that is not a list", () => {
        expect(() => AuthorDocDiff.deserialize("{}")).toThrow();
    });

    it("is not read from a list of things that are not changes", () => {
        expect(() => AuthorDocDiff.deserialize("[3]")).toThrow();
    });

    it("is not read when one of its changes does not define a change", () => {
        expect(() => AuthorDocDiff.deserialize('[{"change":"cell_text_changed"}]')).toThrow();
    });

    it("writes characters outside ascii as they are", () => {
        const documentDiff = new AuthorDocDiff([new CellTextChanged("c1", 0, "", "“Zażółć” — 雪")]);

        const text = documentDiff.serialize();

        expect(text).toBe(
            '[{"change":"cell_text_changed","cell_id":"c1","from_character":0,"text_removed":"","text_written":"“Zażółć” — 雪"}]',
        );
    });
});
