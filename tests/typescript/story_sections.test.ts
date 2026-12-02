import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { PlotCell, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import {
    moveTheSectionDown,
    moveTheSectionUp,
    removeTheSection,
    standsOutsideTheStory,
} from "../../typescript/story_sections";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";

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

describe("changing a section", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new ChapterCell("One", "", false, "ch1"),
            SHE_SAW,
            new ChapterCell("Two", "", false, "ch2"),
            HE_HEARD,
            THE_BELL,
            THE_PLOT,
        ]);

    it.each([
        [
            "moved up takes its passages and events with it",
            moveTheSectionUp,
            "ch2",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "moved down leaves the passages and events after it",
            moveTheSectionDown,
            "ch1",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "removed leaves the passages and events after it",
            removeTheSection,
            "ch1",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        ["removed loses the passages and events in it", removeTheSection, "ch2", [], null],
    ] as const)(
        "keeps passages and events on their words: %s",
        (_, change, cellId, expectedReferences, expectedWords) => {
            const document = writtenDocument();

            const changed = change(document, cellId);

            const [concept] = new SalientConceptsIterator(changed);
            const [plot] = new PlotsIterator(changed);
            const [event] = plot.nodes;
            expect(concept.references).toEqual(expectedReferences);
            expect(event.storyWordRange).toEqual(expectedWords);
        },
    );
});

describe("standing outside the story", () => {
    it.each([
        ["a character", "character", true],
        ["a place", "place", true],
        ["a salient concept", "salient-concept", true],
        ["a plot", "plot", true],
        ["a chapter", "chapter", false],
        ["a markdown cell", "markdown", false],
    ] as const)("is said of the kinds that tell no story: %s", (_, kind, expected) => {
        const standsOutside = standsOutsideTheStory(kind);

        expect(standsOutside).toBe(expected);
    });
});
