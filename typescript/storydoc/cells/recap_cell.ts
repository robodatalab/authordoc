import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const RECAP = "recap";

const DOCUMENTS = "documents";

export class RecapCell extends Cell {
    constructor(
        readonly documents: string = "",
        private _recapText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get recapText(): string {
        return this._recapText;
    }

    setRecapText(recapText: string): void {
        this._recapText = recapText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): RecapCell {
        const clonedCell = new RecapCell(
            this.documents,
            this._recapText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const allAttributes = { [DOCUMENTS]: this.documents };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            RECAP,
            this.uniqueId,
            attributes,
            this._folded,
            this.recapText,
        );
        return text;
    }

    static deserialize(text: string): RecapCell {
        const attributes = deserializeAttributes(text);
        const recapText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const documents = attributes[DOCUMENTS] ?? "";
        const recap = new RecapCell(
            documents,
            recapText,
            folded,
            uniqueId,
        );
        return recap;
    }
}
