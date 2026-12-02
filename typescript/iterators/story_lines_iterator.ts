import type { Cell } from "../storydoc/cell";
import { MARKER, SUGGESTION_MARKER, splitComments } from "../storydoc/parser";
import type { Document } from "../storydoc/storydoc";
import { ProseCellsIterator } from "./prose_cells_iterator";

/**
 * The story itself, line by line: the prose of the markdown cells,
 * by the line of the document each is written on.
 */
export class StoryLinesIterator implements Iterable<[number, string]> {
    constructor(
        private readonly document: Document,
        private readonly cells: readonly Cell[] | null = null,
    ) {}

    *[Symbol.iterator](): Iterator<[number, string]> {
        const lines = this.document.lines;
        const lineIndicesByCell: number[][] = [];
        let inCell = false;
        for (const [index, line] of lines.entries()) {
            if (SUGGESTION_MARKER.test(line)) {
                inCell = false;
                continue;
            }
            if (MARKER.test(line)) {
                lineIndicesByCell.push([]);
                inCell = true;
                continue;
            }
            if (inCell && line !== "") {
                lineIndicesByCell[lineIndicesByCell.length - 1].push(index);
            }
        }

        const proseCells = new ProseCellsIterator(this.document);
        const proseCellIds = new Set<string>();
        for (const proseCell of proseCells) {
            proseCellIds.add(proseCell.uniqueId);
        }
        const documentCells = this.document.cells;
        const selectedCells = this.cells ?? documentCells;
        const selectedCellIds = new Set(
            selectedCells.map((selectedCell) => selectedCell.uniqueId),
        );
        for (const [cellIndex, cell] of documentCells.entries()) {
            const lineIndices = lineIndicesByCell[cellIndex];
            if (
                !proseCellIds.has(cell.uniqueId) ||
                !selectedCellIds.has(cell.uniqueId)
            ) {
                continue;
            }
            if (lineIndices === undefined || lineIndices.length === 0) {
                continue;
            }
            const first = lineIndices[0];
            const final = lineIndices[lineIndices.length - 1];
            const coveredLineIndices = Array.from(
                { length: final + 1 - first },
                (_, offset) => first + offset,
            );
            const coveredLines = coveredLineIndices.map((i) => lines[i]);
            // A cell's prose may carry the author's own notes, and those are no
            // more story than the markers around them.
            const contentRanges = splitComments(coveredLines, coveredLineIndices);
            for (const [rangeStart, rangeEnd] of contentRanges) {
                for (let index = rangeStart; index < rangeEnd + 1; index += 1) {
                    if (lines[index].trim()) {
                        yield [index, lines[index]];
                    }
                }
            }
        }
    }
}
