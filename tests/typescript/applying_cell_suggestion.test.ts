import { describe, expect, it } from "vitest";

import { ChapterCell } from "../../typescript/cells/chapter_cell";
import { CharacterCell } from "../../typescript/cells/character_cell";
import { CellHeaderChanged } from "../../typescript/changes/cell_header_changed";
import { CellSuggestionChanged } from "../../typescript/changes/cell_suggestion_changed";
import { CellTextChanged } from "../../typescript/changes/cell_text_changed";
import { AuthorDocDiff } from "../../typescript/diff";
import { Document } from "../../typescript/storydoc";
import { Suggestion } from "../../typescript/suggestion";

describe("CellSuggestionChanged — a change to the suggestion for a cell", () => {
    it("changes the suggestion for the markdown of a cell", () => {
        const document = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last"),
                    ]),
                ),
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last, slowly"),
                    ]),
                ),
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
        const document = new Document(`<!-- cell: chapter id="h1" title="Bell" -->

The bell rings.

<!-- suggestion: id="h1" -->
<!-- change: header kind="chapter" before-title="Bell" after-title="The bell tolls" -->
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "h1",
                new Suggestion(
                    "h1",
                    new AuthorDocDiff([
                        new CellHeaderChanged(
                            new ChapterCell("Bell", "", false, null, "h1"),
                            new ChapterCell(
                                "The bell tolls",
                                "",
                                false,
                                null,
                                "h1",
                            ),
                        ),
                    ]),
                ),
                new Suggestion(
                    "h1",
                    new AuthorDocDiff([
                        new CellHeaderChanged(
                            new ChapterCell("Bell", "", false, null, "h1"),
                            new ChapterCell(
                                "Night bell",
                                "",
                                false,
                                null,
                                "h1",
                            ),
                        ),
                    ]),
                ),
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
        const document = new Document(`<!-- cell: character id="v1" title="Varn" -->

A quiet man.

<!-- suggestion: id="v1" -->
<!-- change: header kind="character" before-title="Varn" after-title="Varn the Quiet" -->
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "v1",
                new Suggestion(
                    "v1",
                    new AuthorDocDiff([
                        new CellHeaderChanged(
                            new CharacterCell("Varn", "", false, null, "v1"),
                            new CharacterCell(
                                "Varn the Quiet",
                                "",
                                false,
                                null,
                                "v1",
                            ),
                        ),
                    ]),
                ),
                new Suggestion(
                    "v1",
                    new AuthorDocDiff([
                        new CellHeaderChanged(
                            new CharacterCell("Varn", "", false, null, "v1"),
                            new CharacterCell(
                                "Varn of the Hill",
                                "",
                                false,
                                null,
                                "v1",
                            ),
                        ),
                    ]),
                ),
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
        const document = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                undefined,
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last"),
                    ]),
                ),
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
        const document = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last"),
                    ]),
                ),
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
        const document = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const diff = new AuthorDocDiff([
            new CellSuggestionChanged(
                "c1",
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last"),
                    ]),
                ),
                new Suggestion(
                    "c1",
                    new AuthorDocDiff([
                        new CellTextChanged("c1", 16, "", " at last, slowly"),
                    ]),
                ),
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
        const documentBefore = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const documentAfter = new Document(`<!-- cell: markdown id="c1" -->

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
                    new Suggestion(
                        "c1",
                        new AuthorDocDiff([
                            new CellTextChanged("c1", 16, "", " at last"),
                        ]),
                    ),
                    new Suggestion(
                        "c1",
                        new AuthorDocDiff([
                            new CellTextChanged(
                                "c1",
                                16,
                                "",
                                " at last, slowly",
                            ),
                        ]),
                    ),
                ),
            ]),
        );
    });

    it("brings back a deleted cell with its suggestion when inverted", () => {
        const documentBefore = new Document(`<!-- cell: markdown id="c1" -->

She saw the door.

<!-- suggestion: id="c1" -->
<!-- change: text from="16" removed="" written=" at last" -->

<!-- cell: markdown id="c2" -->

He heard the bell.
`);
        const documentAfter = new Document(`<!-- cell: markdown id="c2" -->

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
