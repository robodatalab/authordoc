import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const PART = "part";

const TITLE = "title";

export class PartCell extends Cell {
    constructor(
        readonly title: string = "",
        private _partText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get partText(): string {
        return this._partText;
    }

    setPartText(partText: string): void {
        this._partText = partText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): PartCell {
        const clonedCell = new PartCell(
            this.title,
            this._partText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const allAttributes = { [TITLE]: this.title };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            PART,
            this.uniqueId,
            attributes,
            this._folded,
            this.partText,
        );
        return text;
    }

    static deserialize(text: string): PartCell {
        const attributes = deserializeAttributes(text);
        const partText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const part = new PartCell(
            title,
            partText,
            folded,
            uniqueId,
        );
        return part;
    }
}
