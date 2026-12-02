import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { PlotCell, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";
import { withSynchronizedPassages } from "../../typescript/passages_synchronizer";

// The story: "She saw the door." in c2, "He heard the bell." in c3.
// The concept points at "the bell." in c3, the event at all of c3.
const SHE_SAW = new MarkdownCell("She saw the door.", false, "c2");

const HE_HEARD = new MarkdownCell("He heard the bell.", false, "c3");

const THE_BELL = new SalientConceptCell(
    "Bell",
    [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
    "What he heard.",
    false,
    "k1",
);

const THE_PLOT = new PlotCell(
    "The bell",
    [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))],
    [],
    "",
    false,
    "p1",
);

describe("replacing a cell", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("The lantern had gone out.", false, "m1"),
            new MarkdownCell("The door stood open.", false, "m2"),
        ]);

    it("puts the cell in the place of the one with its id", () => {
        const document = writtenDocument();
        const lit = new MarkdownCell("The lantern was lit.", false, "m1");

        document.setCell(lit);

        expect(document.cells.map((cell) => cell.serialize())).toEqual([
            '<!-- cell: markdown id="m1" -->\n\nThe lantern was lit.',
            '<!-- cell: markdown id="m2" -->\n\nThe door stood open.',
        ]);
        expect(document.text).toContain("The lantern was lit.");
    });

    it("leaves a clone taken before as it was", () => {
        const document = writtenDocument();
        const clonedDocument = document.clone();
        const textBefore = document.serialize();
        const lit = new MarkdownCell("The lantern was lit.", false, "m1");

        document.setCell(lit);

        expect(clonedDocument.serialize()).toBe(textBefore);
    });

    it("changes nothing when no cell has the id", () => {
        const document = writtenDocument();
        const cellsBefore = [...document.cells];
        const bell = new MarkdownCell("A bell rang.", false, "m3");

        document.setCell(bell);

        expect(document.cells).toEqual(cellsBefore);
    });
});

describe("changing a document", () => {
    const writtenDocument = () => Document.fromCells([SHE_SAW, HE_HEARD, THE_BELL, THE_PLOT]);

    it.each([
        [
            "a word written in a cell before them leaves them",
            new MarkdownCell("She saw the old door.", false, "c2"),
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "a word of theirs written over keeps them",
            new MarkdownCell("He heard the bells.", false, "c3"),
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 19))],
            new StoryWordRange("c3", 0, 19),
        ],
        [
            "the words they point at deleted lose them",
            new MarkdownCell("He heard", false, "c3"),
            [],
            new StoryWordRange("c3", 0, 8),
        ],
    ] as const)(
        "with a cell keeps passages and events on their words: %s",
        (_, cell, expectedReferences, expectedWords) => {
            const document = writtenDocument();

            const newDocument = document.clone();
            newDocument.setCell(cell);
            const changed = withSynchronizedPassages(document, newDocument);

            const [concept] = new SalientConceptsIterator(changed);
            const [plot] = new PlotsIterator(changed);
            const [event] = plot.nodes;
            expect(concept.references).toEqual(expectedReferences);
            expect(event.storyWordRange).toEqual(expectedWords);
        },
    );

    it("has cells that are a copy that changes no document", () => {
        const document = writtenDocument();
        const cells = document.cells;

        // @ts-expect-error: a document's cells are read-only.
        cells.splice(0);

        expect(document.cells).toHaveLength(4);
    });

    it("has cells that cannot be set", () => {
        const document = writtenDocument();

        expect(() => {
            // @ts-expect-error: a document has no setter for its cells.
            document.cells = [];
        }).toThrow(TypeError);
    });

    it("has a path that cannot be set", () => {
        const document = writtenDocument();

        expect(() => {
            // @ts-expect-error: a document has no setter for its path.
            document.path = "elsewhere.author";
        }).toThrow(TypeError);
    });
});

describe("getting a cell", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("The lantern had gone out.", false, "m1"),
            new UnknownCell("epigraph", {}, "A line.", false, "e1"),
            new UnknownCell("epigraph", {}, "Another line.", false, "e2"),
        ]);

    it("gives a cell of a known type", () => {
        const document = writtenDocument();

        const found = document.getCell(MarkdownCell, "markdown");

        expect(found).toEqual(
            expect.objectContaining({ uniqueId: "m1", markdownText: "The lantern had gone out." }),
        );
    });

    it.each([
        [
            "the first of two cells of the kind",
            "epigraph",
            expect.objectContaining({ uniqueId: "e1", bodyText: "A line." }),
        ],
        ["none when no cell has the kind", "dedication", undefined],
        ["none when the cell of the kind is of another type", "markdown", undefined],
    ] as const)("gives the first unknown cell with the kind: %s", (_, kind, expected) => {
        const document = writtenDocument();

        const found = document.getCell(UnknownCell, kind);

        expect(found).toEqual(expected);
    });
});
