import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { PlotCell, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import type { Cell } from "../../typescript/storydoc/cell";
import { StoryWordsIterator } from "../../typescript/iterators/story_words_iterator";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";
import { withSynchronizedPassages } from "../../typescript/passages_synchronizer";

describe("Document.setCells", () => {
    // The story: "She saw the door." in c2, "He heard the bell." in c3.
    // The concept points at "the bell." in c3, the event at all of c3.
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("She saw the door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new SalientConceptCell(
                "Bell",
                [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
                "What he heard.",
                false,
                "k1",
            ),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
        ]);

    it.each<[string, Cell[], string]>([
        [
            "a cell added",
            [
                new MarkdownCell("She saw the door.", false, "c2"),
                new MarkdownCell("It rang.", false, "c4"),
                new MarkdownCell("He heard the bell.", false, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
            "She saw the door. It rang. He heard the bell.",
        ],
        [
            "a cell removed",
            [
                new MarkdownCell("He heard the bell.", false, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
            "He heard the bell.",
        ],
        [
            "the cells reordered",
            [
                new MarkdownCell("He heard the bell.", false, "c3"),
                new MarkdownCell("She saw the door.", false, "c2"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
            "He heard the bell. She saw the door.",
        ],
    ])("the story is told in the order of the cells: %s", (_, cells, expectedStory) => {
        const document = writtenDocument();

        document.setCells(cells);

        const storyWords = new StoryWordsIterator(document);
        const words = Array.from(storyWords, (word) => word.text);
        const story = words.join(" ");
        expect(story).toBe(expectedStory);
    });

    it.each<[string, Cell[]]>([
        [
            "a cell is added",
            [
                new MarkdownCell("She saw the door.", false, "c2"),
                new MarkdownCell("It rang.", false, "c4"),
                new MarkdownCell("He heard the bell.", false, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
        ],
        [
            "a cell before them is removed",
            [
                new MarkdownCell("He heard the bell.", false, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
        ],
        [
            "the cells are reordered",
            [
                new MarkdownCell("He heard the bell.", false, "c3"),
                new MarkdownCell("She saw the door.", false, "c2"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            ],
        ],
    ])("passages and events keep their words when %s", (_, cells) => {
        const document = writtenDocument();

        const newDocument = document.clone();
        newDocument.setCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the bell.");
        expect(storyWords.text(event.storyWordRange!)).toBe("He heard the bell.");
    });

    it("passages and events lose the words of a removed cell", () => {
        const document = writtenDocument();

        const newDocument = document.clone();
        newDocument.setCells([
            new MarkdownCell("She saw the door.", false, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
        ]);
        const changed = withSynchronizedPassages(document, newDocument);

        const [concept] = new SalientConceptsIterator(changed);
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(concept.references).toEqual([]);
        expect(event.storyWordRange).toBeNull();
    });

    it("a cell added points at the words it sets", () => {
        const document = writtenDocument();

        const newDocument = document.clone();
        newDocument.setCells([
            new MarkdownCell("She saw the door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, "p1"),
            new SalientConceptCell("Door", [new SalientConceptReference("r2", new StoryWordRange("c2", 8, 17))], "What she saw.", false, "k2"),
        ]);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [, door] = new SalientConceptsIterator(changed);
        const [reference] = door.references;
        expect(storyWords.text(reference.storyWordRange)).toBe("the door.");
    });
});
