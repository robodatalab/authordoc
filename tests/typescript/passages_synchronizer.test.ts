import { describe, expect, it } from "vitest";

import { PlotEdge, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { Document } from "../../typescript/storydoc/storydoc";
import { synchronizePassages } from "../../typescript/passages_synchronizer";

const THE_CHAPTER = '<!-- cell: chapter title="One" id="c1" -->\n';
const THE_NOTE = '<!-- cell: note id="n1" -->\n\n<!--\nNot a story word.\n-->\n';
const HE_HEARD = '<!-- cell: markdown id="c3" -->\n\nHe heard the bell.\n';
const IT_RANG = '<!-- cell: markdown id="c4" -->\n\nIt rang.\n';

function sheSaw(door: string): string {
    return `<!-- cell: markdown id="c2" -->\n\n${door}\n`;
}

function theConcept(words: string): string {
    return `<!-- cell: salient-concept title="Door" words="${words}" id="k1" -->\n\nWhat she saw.\n`;
}

function thePlot(nodes: string, edges: string): string {
    return `<!-- cell: plot title="The bell" nodes="${nodes}" edges="${edges}" id="p1" -->\n\nHe hears the bell.\n`;
}

function withThePassagesInStep(beforeText: string, afterText: string): Document {
    const before = Document.deserialize(beforeText);
    const after = Document.deserialize(afterText);
    const passagesMoved = synchronizePassages(before, after);
    return passagesMoved.apply(after);
}

describe("a salient concept's passages, as the author writes in a cell", () => {
    it("stay when a word is written in a cell before them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
        });
    });

    it("take in a word written among them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:4-17")].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, theConcept("r1:c2:4-17")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 4, 21))],
        });
    });

    it("leave out a word written just before them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
            [sheSaw("She saw quietly the door."), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 16, 25))],
        });
    });

    it("leave out a word written just after them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:4-11")].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, theConcept("r1:c2:4-11")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 4, 11))],
        });
    });

    it("keep a word of theirs that was written over", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:4-17")].join("\n"),
            [sheSaw("She sees the door."), HE_HEARD, theConcept("r1:c2:4-17")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 4, 18))],
        });
    });

    it("lose a passage whose words were all deleted", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:4-7, r2:c2:8-17")].join("\n"),
            [sheSaw("She saw"), HE_HEARD, theConcept("r1:c2:4-7, r2:c2:8-17")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 4, 7))],
        });
    });

    it("are gone when every one of them was deleted", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
            [sheSaw("She saw"), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({ references: [] });
    });

    it("stay with cells that are not prose around them", () => {
        const story = withThePassagesInStep(
            [THE_CHAPTER, sheSaw("She saw the door."), THE_NOTE, HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
            [THE_CHAPTER, sheSaw("She saw the old door."), THE_NOTE, HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
        });
    });
});

describe("a salient concept's passages, as the author adds, takes out and moves cells", () => {
    it("stay when a cell is written before them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
            [sheSaw("She saw the door."), IT_RANG, HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
        });
    });

    it("stay when a cell before them is taken out", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
            [HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
        });
    });

    it("go with the cell they stand in when it moves", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c3:9-18")].join("\n"),
            [HE_HEARD, sheSaw("She saw the door."), theConcept("r1:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
        });
    });

    it("are gone with the cell they stand in", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:8-17, r2:c3:9-18")].join("\n"),
            [HE_HEARD, theConcept("r1:c2:8-17, r2:c3:9-18")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r2", new StoryWordRange("c3", 9, 18))],
        });
    });
});

describe("a salient concept's passages the change writes itself", () => {
    it("are left as the change writes them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, theConcept("r1:c2:12-21")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 12, 21))],
        });
    });

    it("are left as they come when the concept is added", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, theConcept("r1:c2:12-21")].join("\n"),
        );

        expect(story.cellWithId("k1")).toMatchObject({
            references: [new SalientConceptReference("r1", new StoryWordRange("c2", 12, 21))],
        });
    });
});

describe("a plot's nodes", () => {
    it("move on when a word is written before them", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, thePlot("n-she:c2:0-3, n-door:c2:12-17", "e-1:n-she>n-door")].join("\n"),
            [sheSaw("She saw the old door."), HE_HEARD, thePlot("n-she:c2:0-3, n-door:c2:12-17", "e-1:n-she>n-door")].join("\n"),
        );

        expect(story.cellWithId("p1")).toMatchObject({
            nodes: [
                new PlotNode("n-she", new StoryWordRange("c2", 0, 3)),
                new PlotNode("n-door", new StoryWordRange("c2", 16, 21)),
            ],
            edges: [new PlotEdge("e-1", "n-she", "n-door")],
        });
    });

    it("stay in the plot with their edges, told by no words, when all their words are deleted", () => {
        const story = withThePassagesInStep(
            [sheSaw("She saw the door."), HE_HEARD, thePlot("n-she:c2:0-3, n-door:c2:8-17, n-bell:c3:9-18", "e-1:n-she>n-door, e-2:n-she>n-bell")].join("\n"),
            [sheSaw("She saw"), HE_HEARD, thePlot("n-she:c2:0-3, n-door:c2:8-17, n-bell:c3:9-18", "e-1:n-she>n-door, e-2:n-she>n-bell")].join("\n"),
        );

        expect(story.cellWithId("p1")).toMatchObject({
            nodes: [
                new PlotNode("n-she", new StoryWordRange("c2", 0, 3)),
                new PlotNode("n-door", null),
                new PlotNode("n-bell", new StoryWordRange("c3", 9, 18)),
            ],
            edges: [
                new PlotEdge("e-1", "n-she", "n-door"),
                new PlotEdge("e-2", "n-she", "n-bell"),
            ],
        });
    });
});

describe("a change that moves no passage", () => {
    it("asks for no change of its own", () => {
        const before = Document.deserialize(
            [sheSaw("She saw the door."), HE_HEARD, theConcept("r1:c2:8-17")].join("\n"),
        );
        const after = Document.deserialize(
            [
                sheSaw("She saw the door."),
                '<!-- cell: markdown id="c3" -->\n\nHe heard the bells.\n',
                theConcept("r1:c2:8-17"),
            ].join("\n"),
        );

        const passagesMoved = synchronizePassages(before, after);

        expect(passagesMoved.isEmpty()).toBe(true);
    });
});

describe("the suggestion of a salient concept", () => {
    it("stays on when the passages of the concept are moved", () => {
        const oldDocument = Document.deserialize(
            '<!-- cell: markdown id="c2" -->\n\nShe saw the door.\n\n' +
                '<!-- cell: salient-concept id="k1" title="Door" words="r1:c2:12-16" -->\n',
        );
        const newDocument = Document.deserialize(
            '<!-- cell: markdown id="c2" -->\n\nAt last she saw the door.\n\n' +
                '<!-- cell: salient-concept id="k1" title="Door" words="r1:c2:12-16" -->\n',
        );
        const concept = newDocument.cellWithId("k1") as SalientConceptCell;
        concept.startSuggestion();
        const passagesMovedDiff = synchronizePassages(oldDocument, newDocument);

        const synchronizedDocument = passagesMovedDiff.apply(newDocument);

        const synchronizedConcept = synchronizedDocument.cellWithId("k1") as SalientConceptCell;
        const expectedRange = new StoryWordRange("c2", 20, 24);
        const expectedReference = new SalientConceptReference("r1", expectedRange);
        expect([synchronizedConcept.hasSuggestion(), synchronizedConcept.references]).toEqual([
            true,
            [expectedReference],
        ]);
    });
});
