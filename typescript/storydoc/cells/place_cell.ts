import type { Document } from "../storydoc";
import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const PLACE = "place";

const TITLE = "title";
const PARENT = "parent";

@register(PLACE)
export class PlaceCell extends Cell {
    constructor(
        readonly title: string = "",
        private _description: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
        private _parentId: string = "",
    ) {
        super(uniqueId);
    }

    get parentId(): string {
        return this._parentId;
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

    setParent(parent: PlaceCell | null): void {
        const parentId = parent?.uniqueId ?? "";
        this._parentId = parentId;
    }

    get description(): string {
        return this._description;
    }

    setDescription(description: string): void {
        this._description = description;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    protected serializeImpl(): string {
        const allAttributes = { [TITLE]: this.title, [PARENT]: this.parentId };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            PLACE,
            this.uniqueId,
            attributes,
            this._folded,
            this.description,
        );
        return text;
    }

    protected static deserializeImpl(text: string): PlaceCell {
        const kind = deserializeKind(text);
        if (kind !== PLACE) {
            throw new Error(`No "${PLACE}" cell is written as "${kind}"`);
        }
        const attributes = deserializeAttributes(text);
        const description = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const parentId = attributes[PARENT] ?? "";
        const place = new PlaceCell(
            title,
            description,
            folded,
            uniqueId,
            parentId,
        );
        return place;
    }
}
