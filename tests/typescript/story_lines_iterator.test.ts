import { describe, expect, it } from "vitest";

import { StoryLinesIterator } from "../../typescript/iterators/story_lines_iterator";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

describe("the story lines of a document", () => {
    it("are the same when a cell that holds a line separator has a suggestion on", () => {
        const firstMarkdown = new MarkdownCell("One.\u2028Two.", false, "c1");
        firstMarkdown.startSuggestion();
        const secondMarkdown = new MarkdownCell("Three.", false, "c2");
        const document = Document.fromCells([firstMarkdown, secondMarkdown]);
        const storyLines = new StoryLinesIterator(document);

        const lines = Array.from(storyLines, ([, line]) => line);

        expect(lines).toEqual(["One.", "Two.", "Three."]);
    });
});
