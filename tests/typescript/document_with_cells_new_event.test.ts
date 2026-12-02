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

    it.each<Cell[]>([
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, "k1"),
            new MarkdownCell("She saw the old door.", false, "c2"),
            new MarkdownCell("He heard the bell.", false, "c3"),
        ],
    ])("content is invariant under different ordering of the cells when a new event is set against new prose: %#", (...cells) => {
        const document = writtenDocument();

        const newDocument = document.clone();
        newDocument.setCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [bell, door] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the bell.");
        expect(storyWords.text(bell.storyWordRange!)).toBe("He heard the bell.");
        expect(storyWords.text(door.storyWordRange!)).toBe("the old door.");
    });
});
