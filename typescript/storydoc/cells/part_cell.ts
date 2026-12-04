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

export const PART = "part";

const TITLE = "title";

@register(PART)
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

    protected serializeImpl(): string {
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

    protected static deserializeImpl(text: string): PartCell {
        const kind = deserializeKind(text);
        if (kind !== PART) {
            throw new Error(`No "${PART}" cell is written as "${kind}"`);
        }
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
