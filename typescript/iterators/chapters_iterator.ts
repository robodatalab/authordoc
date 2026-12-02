import type { Cell } from "../storydoc/cell";
import { ChapterCell } from "../storydoc/cells/chapter_cell";
import type { Document } from "../storydoc/storydoc";
import { ChapterLinesIterator } from "./chapter_lines_iterator";

/** The raw contents of chapters - stripped of comments and any other information */
export class ChaptersIterator implements Iterable<
    [string, ChapterLinesIterator]
> {
    constructor(private readonly document: Document) {}

    *[Symbol.iterator](): Iterator<[string, ChapterLinesIterator]> {
        let chapterCount = 0;
        let title: string | null = null;
        let chapterCells: Cell[] = [];
        for (const cell of this.document.cells) {
            if (cell instanceof ChapterCell) {
                if (title !== null) {
                    const chapterLines = new ChapterLinesIterator(
                        this.document,
                        chapterCells,
                    );
                    yield [title, chapterLines];
                }
                chapterCount += 1;
                title = cell.title || `Chapter ${chapterCount}`;
                chapterCells = [];
            } else if (title !== null) {
                chapterCells.push(cell);
            }
        }
        if (title !== null) {
            const chapterLines = new ChapterLinesIterator(
                this.document,
                chapterCells,
            );
            yield [title, chapterLines];
        }
    }
}
