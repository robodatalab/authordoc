import type { PlaceCell } from "../storydoc/cells/place_cell";
import type { Document } from "../storydoc/storydoc";

export class BreadthFirstPlacesIterator implements Iterable<PlaceCell> {
    constructor(
        private readonly document: Document,
        private readonly place: PlaceCell,
    ) {}

    *[Symbol.iterator](): Iterator<PlaceCell> {
        const placesToVisit: PlaceCell[] = [];
        let currentPlace: PlaceCell | undefined = this.place;
        while (currentPlace !== undefined) {
            const children = currentPlace.children(this.document);
            yield* children;
            placesToVisit.push(...children);
            currentPlace = placesToVisit.shift();
        }
    }
}
