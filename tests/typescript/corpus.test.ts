import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { AuthorDocDiff } from "../../typescript/diff";
import { deserializeKind, deserializeSource } from "../../typescript/storydoc/parser";

interface CorpusCase {
    name: string;
    text: string;
    cells: { kind: string; source: string; id: string }[];
    suggestions: { id: string; changes: string[] }[];
    dumped: string;
}

const CORPUS: { cases: CorpusCase[] } = JSON.parse(
    readFileSync(join(__dirname, "../storydoc_corpus.json"), "utf-8"),
);

describe("the shared corpus — the same documents authordoc/parser.py reads", () => {
    it.each(CORPUS.cases)("reads $name", ({ text, cells }) => {
        const document = Document.deserialize(text);
        const parsed = document.cells.map((cell) => {
            const cellText = cell.serialize();
            const kind = deserializeKind(cellText);
            const source = deserializeSource(cellText);
            return { kind, source, id: cell.uniqueId };
        });

        expect(parsed).toEqual(cells);
    });

    it.each(CORPUS.cases)("reads the suggestions of $name", ({ text, suggestions }) => {
        const document = Document.deserialize(text);
        const parsed = document.suggestions.map((suggestion) => ({
            id: suggestion.cellId,
            changes: AuthorDocDiff.fromSuggestion(suggestion).changes.map((change) => change.constructor.name),
        }));

        expect(parsed).toEqual(suggestions);
    });

    it.each(CORPUS.cases)(
        "writes back byte for byte: $name",
        ({ text, dumped }) => {
            const document = Document.deserialize(text);

            const written = document.serialize();

            expect(written).toBe(dumped);
        },
    );

    it.each(CORPUS.cases)("survives a round trip: $name", ({ text }) => {
        const document = Document.deserialize(text);
        const written = document.serialize();

        const readBack = Document.deserialize(written);
        const writtenAgain = readBack.serialize();

        expect(writtenAgain).toBe(written);
    });
});
