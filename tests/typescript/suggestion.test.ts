import { describe, expect, it } from "vitest";

import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { AuthorDocDiff, CellHeaderChanged, CellRemoved, CellTextChanged } from "../../typescript/diff";
import { Document } from "../../typescript/storydoc/storydoc";

const WITH_A_SUGGESTION =
    '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n' +
    '<!-- suggestion: id="c1" -->\n' +
    '<!-- change: text from="16" removed="" written=" at last" -->\n\n' +
    '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n';

const THE_CHAPTER_BEFORE =
    '<!-- cell: chapter id="h1" title="Bell" -->\n\nThe bell rings.\n';

const THE_CHAPTER_AFTER =
    '<!-- cell: chapter id="h1" title="The bell tolls" folded="true" -->\n\nThe bell tolls at night.\n';

describe("Suggestion — a change proposed to a cell, kept beside it as the diff the diff tool takes", () => {
    it("is read after the cell it patches, leaving the cells as they are", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);

        const [suggestion] = document.suggestions;

        expect([
            document.cells.map((cell) => cell.serialize()),
            document.suggestions.length,
            suggestion.cellId,
        ]).toEqual([
            [
                '<!-- cell: markdown id="c1" -->\n\nShe saw the door.',
                '<!-- cell: markdown id="c2" -->\n\nHe heard the bell.',
            ],
            1,
            "c1",
        ]);
    });

    it("carries a diff that patches its cell", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);
        const suggestion = document.suggestionFor("c1")!;

        const diffOfTheSuggestion = AuthorDocDiff.fromSuggestion(suggestion);
        const patched = diffOfTheSuggestion.apply(document);

        const patchedCell = patched.cellWithId("c1");
        const patchedCellText = patchedCell?.serialize();

        expect(patchedCellText).toBe('<!-- cell: markdown id="c1" -->\n\nShe saw the door at last.');
    });

    it("is written back as it was read", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);

        expect(document.serialize()).toBe(WITH_A_SUGGESTION);
    });

    it("is written back by the deprecated text, too, until it is retired", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);

        expect(document.text).toBe(WITH_A_SUGGESTION);
    });

    it("keeps every change of the diff the diff tool gives, through writing and reading back", () => {
        const before = Document.deserialize(THE_CHAPTER_BEFORE);
        const after = Document.deserialize(THE_CHAPTER_AFTER);
        const diff = AuthorDocDiff.diff(before, after);
        const suggestion = diff.toSuggestion("h1");
        const suggested = before.setSuggestion(suggestion);

        const readBack = Document.deserialize(suggested.serialize());
        const suggestionReadBack = readBack.suggestionFor("h1")!;
        const diffOfTheSuggestion = AuthorDocDiff.fromSuggestion(suggestionReadBack);
        const patched = diffOfTheSuggestion.apply(readBack);
        const patchedWritten = Document.fromCells(patched.cells).serialize();

        expect(patchedWritten).toBe(THE_CHAPTER_AFTER);
    });

    it("is refused for a cell the document does not have, when added to it", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const emptyDiff = new AuthorDocDiff([]);
        const suggestion = emptyDiff.toSuggestion("c9");

        expect(() => document.setSuggestion(suggestion)).toThrow(
            "The suggestion is for cell c9, which the document does not have",
        );
    });

    it("is refused for a cell the document does not have, when the document is built with it", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const emptyDiff = new AuthorDocDiff([]);
        const suggestion = emptyDiff.toSuggestion("c9");

        expect(() => Document.fromCells(document.cells, null, [suggestion])).toThrow(
            "The suggestion is for cell c9, which the document does not have",
        );
    });

    it("is refused for a cell the document does not have, when read", () => {
        const text =
            '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n' +
            '<!-- suggestion: id="c9" -->\n' +
            '<!-- change: text from="0" removed="" written="He heard the bell." -->\n';

        expect(() => Document.deserialize(text)).toThrow(
            "The suggestion is for cell c9, which the document does not have",
        );
    });

    it("is one per cell: a new one for a cell takes the place of the one before", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);
        const emptyDiff = new AuthorDocDiff([]);

        const suggestion = emptyDiff.toSuggestion("c1");

        const resuggested = document.setSuggestion(suggestion);

        expect(resuggested.suggestions).toEqual([suggestion]);
    });

    it("can be taken off its cell", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);

        const withoutIt = document.withoutSuggestion("c1");

        expect([withoutIt.suggestions, withoutIt.serialize()]).toEqual([
            [],
            '<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n\n<!-- cell: markdown id="c2" -->\n\nHe heard the bell.\n',
        ]);
    });

    it("stays with the document while its cells change", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);
        const [, heHeard] = document.cells;

        const heHeardTwice = heHeard.setSource("He heard the bell twice.");

        const changed = document.setCell(heHeardTwice);

        expect(changed.suggestionFor("c1")?.cellId).toBe("c1");
    });

    it("deleting a cell deletes its suggestion", () => {
        const document = Document.deserialize(WITH_A_SUGGESTION);
        const [sheSaw, heHeard] = document.cells;
        const sheSawRemoved = new CellRemoved(0, sheSaw);
        const removal = new AuthorDocDiff([sheSawRemoved]);

        const deletedWithCells = document.setCells([heHeard]);
        const deletedWithADiff = removal.apply(document);

        expect([deletedWithCells.suggestions, deletedWithADiff.suggestions]).toEqual([[], []]);
    });

    it("is the diff the suggestion was made of", () => {
        const diff = new AuthorDocDiff([new CellTextChanged("c1", 16, "", " at last")]);
        const suggestion = diff.toSuggestion("c1");

        const diffOfTheSuggestion = AuthorDocDiff.fromSuggestion(suggestion);

        expect([suggestion.cellId, diffOfTheSuggestion]).toEqual(["c1", diff]);
    });
});

describe("Suggestion — as a string", () => {
    it("is its marker followed by a change to the markdown of its cell", () => {
        const suggestion = new AuthorDocDiff([new CellTextChanged("c1", 16, "", " at last")]).toSuggestion("c1");

        const text = suggestion.toString();

        expect(text).toBe(`<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->
`);
    });

    it("is its marker followed by a change to the title of a chapter", () => {
        const suggestion = new AuthorDocDiff([
            new CellHeaderChanged(
                new ChapterCell("Bell", "", false, "h1"),
                new ChapterCell("The bell tolls", "", false, "h1"),
            ),
        ]).toSuggestion("h1");

        const text = suggestion.toString();

        expect(text).toBe(`<!-- suggestion: id="h1" -->
<!-- change: header kind="chapter" before-title="Bell" after-title="The bell tolls" -->
`);
    });

    it("is only its marker when it changes nothing", () => {
        const suggestion = new AuthorDocDiff([]).toSuggestion("c1");

        const text = suggestion.toString();

        expect(text).toBe(`<!-- suggestion: id="c1" -->
`);
    });
});
