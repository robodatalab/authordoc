import type { Document } from "../storydoc";
import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const PLACE = "place";

const TITLE = "title";
const PARENT = "parent";

export class PlaceCell extends Cell {
    constructor(
        readonly title: string = "",
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
        readonly parentId: string = "",
    ) {
        super(source, folded, uniqueId);
    }

    parent(document: Document): PlaceCell | undefined {
        const referencedCell = document.cellWithId(this.parentId);
        const parent = referencedCell instanceof PlaceCell ? referencedCell : undefined;
        return parent;
    }

    ancestors(document: Document): PlaceCell[] {
        const ancestors: PlaceCell[] = [];
        let parent = this.parent(document);
        while (parent !== undefined) {
            const ancestor = parent;
            const isCycle =
                ancestor.uniqueId === this.uniqueId ||
                ancestors.some((visitedAncestor) => visitedAncestor.uniqueId === ancestor.uniqueId);
            if (isCycle) {
                return [];
            }
            ancestors.push(ancestor);
            parent = ancestor.parent(document);
        }
        return ancestors;
    }

    children(document: Document): PlaceCell[] {
        const places = document.cells.filter(
            (cell) => cell instanceof PlaceCell,
        );
        const children = places.filter((place) => {
            const [parent] = place.ancestors(document);
            return parent?.uniqueId === this.uniqueId;
        });
        return children;
    }

    withParent(parent: PlaceCell | null): PlaceCell {
        const parentId = parent?.uniqueId ?? "";
        const updatedCell = new PlaceCell(
            this.title,
            this.source,
            this.folded,
            this.uniqueId,
            parentId,
        );
        return updatedCell;
    }

    withSource(source: string): PlaceCell {
        return new PlaceCell(
            this.title,
            source,
            this.folded,
            this.uniqueId,
            this.parentId,
        );
    }

    withFolded(folded: boolean): PlaceCell {
        return new PlaceCell(
            this.title,
            this.source,
            folded,
            this.uniqueId,
            this.parentId,
        );
    }

    serialize(): string {
        const allAttributes = { [TITLE]: this.title, [PARENT]: this.parentId };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            PLACE,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): PlaceCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const parentId = attributes[PARENT] ?? "";
        const place = new PlaceCell(
            title,
            source,
            folded,
            uniqueId,
            parentId,
        );
        return place;
    }
}
