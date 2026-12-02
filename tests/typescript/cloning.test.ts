import { describe, expect, it } from "vitest";

import { AuthorDocDiff, CellTextChanged } from "../../typescript/diff";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

const THE_STORY =
    '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n' +
    '<!-- suggestion: id="c1" -->\n' +
    '<!-- change: text from="16" removed="" written=" at last" -->\n\n' +
    '<!-- cell: plot id="p1" title="The door" -->\n\n' +
    '<ol title="She finds the door.">\n' +
    '<li id="e1">She sees it.</li>\n' +
    "</ol>\n";

describe("the clone of a document", () => {
    it("is written as the document is", () => {
        const document = Document.deserialize(THE_STORY);

        const clonedDocument = document.clone();

        expect(clonedDocument.serialize()).toBe(THE_STORY);
    });

    it("stays as it was when a cell of the document changes", () => {
        const document = Document.deserialize(THE_STORY);
        const clonedDocument = document.clone();
        const sheSaw = document.cellWithId("c1") as MarkdownCell;

        sheSaw.setMarkdownText("She saw the open door.");

        expect(clonedDocument.serialize()).toBe(THE_STORY);
    });

    it("stays as it was when an event of a plot of the document changes", () => {
        const document = Document.deserialize(THE_STORY);
        const clonedDocument = document.clone();
        const [plot] = new PlotsIterator(document);
        const [event] = plot.nodes;

        event.setSummary("She opens it.");

        expect(clonedDocument.serialize()).toBe(THE_STORY);
    });

    it("stays as it was when the cells of the document are replaced", () => {
        const document = Document.deserialize(THE_STORY);
        const clonedDocument = document.clone();

        document.setCells([]);

        expect(clonedDocument.serialize()).toBe(THE_STORY);
    });

    it("differs from the document by the changes made to it", () => {
        const document = Document.deserialize(THE_STORY);
        const clonedDocument = document.clone();
        const sheSaw = clonedDocument.cellWithId("c1") as MarkdownCell;
        sheSaw.setMarkdownText("She saw the open door.");

        const documentDiff = AuthorDocDiff.diff(document, clonedDocument);

        const textChanged = new CellTextChanged("c1", 12, "", "open ");
        expect(documentDiff).toEqual(new AuthorDocDiff([textChanged]));
    });
});
