import { PlaceCell } from "../storydoc/cells/place_cell";
import type { Document } from "../storydoc/storydoc";

export class TopLevelPlacesIterator implements Iterable<PlaceCell> {
    constructor(private readonly document: Document) {}

    *[Symbol.iterator](): Iterator<PlaceCell> {
        for (const cell of this.document.cells) {
            if (cell instanceof PlaceCell) {
                const ancestors = cell.ancestors(this.document);
                if (ancestors.length === 0) {
                    yield cell;
                }
            }
        }
    }
}
