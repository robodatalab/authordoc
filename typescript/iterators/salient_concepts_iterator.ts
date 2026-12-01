import { SalientConceptCell } from "../storydoc/cells/salient_concept_cell";
import type { Document } from "../storydoc/storydoc";

export class SalientConceptsIterator implements Iterable<SalientConceptCell> {
    constructor(private readonly document: Document) {}

    *[Symbol.iterator](): Iterator<SalientConceptCell> {
        for (const cell of this.document.cells) {
            if (cell instanceof SalientConceptCell) {
                yield cell;
            }
        }
    }
}
