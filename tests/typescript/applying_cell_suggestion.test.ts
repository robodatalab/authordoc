import { describe, expect, it } from "vitest";

import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { AuthorDocDiff, CellHeaderChanged, CellSuggestionChanged, CellTextChanged } from "../../typescript/diff";
import { Document } from "../../typescript/storydoc/storydoc";

describe("CellSuggestionChanged — a change to the suggestion for a cell", () => {
    it("survives being serialized and deserialized", () => {
        const suggestionBefore = new AuthorDocDiff([
            new CellTextChanged("c1", 16, "", " at last"),
        ]).toSuggestion("c1");
        const suggestionAfter = new AuthorDocDiff([
            new CellTextChanged("c1", 16, "", ' "at last"\nslowly'),
        ]).toSuggestion("c1");
        const change = new CellSuggestionChanged("c1", suggestionBefore, suggestionAfter);

        const text = change.serialize();
        const deserialized = CellSuggestionChanged.deserialize(text, "c1");

        expect(deserialized).toEqual(change);
    });

    it("survives being serialized and deserialized without a suggestion before", () => {
        const suggestionAfter = new AuthorDocDiff([
            new CellTextChanged("c1", 16, "", " at last"),
        ]).toSuggestion("c1");
        const change = new CellSuggestionChanged("c1", undefined, suggestionAfter);

        const text = change.serialize();
        const deserialized = CellSuggestionChanged.deserialize(text, "c1");

        expect(deserialized).toEqual(change);
    });

    it("is carried by a suggestion", () => {
        const suggestionAfter = new AuthorDocDiff([
            new CellTextChanged("c1", 16, "", " at last"),
        ]).toSuggestion("c1");
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged("c1", undefined, suggestionAfter),
        ]);

        const suggestion = diff.toSuggestion("c1");
        const diffReadBack = AuthorDocDiff.fromSuggestion(suggestion);

        expect(diffReadBack).toEqual(diff);
    });

    it("changes the suggestion for the markdown of a cell", () => {
        const document = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last"),
                ]).toSuggestion("c1"),
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last, slowly"),
                ]).toSuggestion("c1"),
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const changedText = changedDocument.serialize();

        expect(changedText).toBe(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last, slowly" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
    });

    it("changes the suggestion for the title of a chapter", () => {
        const document = Document.deserialize(`<!-- cell: chapter id="h1" title="Bell" -->

The bell rings.

<!-- suggestion: id="h1" -->
<!-- change: header kind="chapter" before-title="Bell" after-title="The bell tolls" -->
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "h1",
                new AuthorDocDiff([
                    new CellHeaderChanged(
                        new ChapterCell("Bell", "", false, "h1"),
                        new ChapterCell(
                            "The bell tolls",
                            "",
                            false,
                            "h1",
                        ),
                    ),
                ]).toSuggestion("h1"),
                new AuthorDocDiff([
                    new CellHeaderChanged(
                        new ChapterCell("Bell", "", false, "h1"),
                        new ChapterCell(
                            "Night bell",
                            "",
                            false,
                            "h1",
                        ),
                    ),
                ]).toSuggestion("h1"),
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const changedText = changedDocument.serialize();

        expect(changedText).toBe(`<!-- cell: chapter id="h1" title="Bell" -->

The bell rings.

<!-- suggestion: id="h1" -->
<!-- change: header kind="chapter" before-title="Bell" after-title="Night bell" -->
`);
    });

    it("changes the suggestion for the title of a character", () => {
        const document = Document.deserialize(`<!-- cell: character id="v1" title="Varn" -->

A quiet man.

<!-- suggestion: id="v1" -->
<!-- change: header kind="character" before-title="Varn" after-title="Varn the Quiet" -->
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "v1",
                new AuthorDocDiff([
                    new CellHeaderChanged(
                        new CharacterCell("Varn", "", false, "v1"),
                        new CharacterCell(
                            "Varn the Quiet",
                            "",
                            false,
                            "v1",
                        ),
                    ),
                ]).toSuggestion("v1"),
                new AuthorDocDiff([
                    new CellHeaderChanged(
                        new CharacterCell("Varn", "", false, "v1"),
                        new CharacterCell(
                            "Varn of the Hill",
                            "",
                            false,
                            "v1",
                        ),
                    ),
                ]).toSuggestion("v1"),
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const changedText = changedDocument.serialize();

        expect(changedText).toBe(`<!-- cell: character id="v1" title="Varn" -->

A quiet man.

<!-- suggestion: id="v1" -->
<!-- change: header kind="character" before-title="Varn" after-title="Varn of the Hill" -->
`);
    });

    it("adds a suggestion for a cell that has none", () => {
        const document = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                undefined,
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last"),
                ]).toSuggestion("c1"),
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const changedText = changedDocument.serialize();

        expect(changedText).toBe(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
    });

    it("removes the suggestion for a cell", () => {
        const document = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last"),
                ]).toSuggestion("c1"),
                undefined,
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const changedText = changedDocument.serialize();

        expect(changedText).toBe(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
    });

    it("puts the suggestion back as it was when inverted", () => {
        const document = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last"),
                ]).toSuggestion("c1"),
                new AuthorDocDiff([
                    new CellTextChanged("c1", 16, "", " at last, slowly"),
                ]).toSuggestion("c1"),
            ),
        ]);

        const changedDocument = diff.applyTheDiff(document);
        const inverseDiff = diff.invert();
        const restoredDocument = inverseDiff.applyTheDiff(changedDocument);
        const restoredText = restoredDocument.serialize();

        expect(restoredText).toBe(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
    });
});

describe("AuthorDocDiff — the change to the suggestions between two documents", () => {
    it("is a change to the suggestion when only the suggestion changed", () => {
        const documentBefore = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const documentAfter = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last, slowly" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);

        const diff = AuthorDocDiff.diff(documentBefore, documentAfter);

        expect(diff).toEqual(
            new AuthorDocDiff([
                new CellSuggestionChanged(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last"),
                    ]).toSuggestion("c1"),
                    new AuthorDocDiff([
                        new CellTextChanged(
                            "c1",
                            16,
                            "",
                            " at last, slowly",
                        ),
                    ]).toSuggestion("c1"),
                ),
            ]),
        );
    });

    it("brings back a deleted cell with its suggestion when inverted", () => {
        const documentBefore = Document.deserialize(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const documentAfter = Document.deserialize(`<!-- cell: markdown id="c2" -->

He heard the bell.
`);

        const diff = AuthorDocDiff.diff(documentBefore, documentAfter);
        const inverseDiff = diff.invert();
        const restoredDocument = inverseDiff.applyTheDiff(documentAfter);
        const restoredText = restoredDocument.serialize();

        expect(restoredText).toBe(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
    });
});
