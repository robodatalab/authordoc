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

export const RECAP = "recap";

const DOCUMENTS = "documents";

@register(RECAP)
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

    protected serializeImpl(): string {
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

    protected static deserializeImpl(text: string): RecapCell {
        const kind = deserializeKind(text);
        if (kind !== RECAP) {
            throw new Error(`No "${RECAP}" cell is written as "${kind}"`);
        }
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
