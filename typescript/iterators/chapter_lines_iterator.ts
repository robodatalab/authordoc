import type { Cell } from "../storydoc/cell";
import type { Document } from "../storydoc/storydoc";
import { StoryLinesIterator } from "./story_lines_iterator";

export class ChapterLinesIterator implements Iterable<[number, string]> {
    constructor(
        private readonly document: Document,
        private readonly cells: readonly Cell[],
    ) {}

    *[Symbol.iterator](): Iterator<[number, string]> {
        const linesOfTheCells = new StoryLinesIterator(
            this.document,
            this.cells,
        );
        yield* linesOfTheCells;
    }

    text(): string {
        const lines = Array.from(this, ([, line]) => line);
        return lines.join("\n");
    }
}
