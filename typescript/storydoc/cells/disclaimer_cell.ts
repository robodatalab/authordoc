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

export const DISCLAIMER = "disclaimer";

const TITLE = "title";

@register(DISCLAIMER)
export class DisclaimerCell extends Cell {
    constructor(
        readonly title: string = "",
        private _disclaimerText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get disclaimerText(): string {
        return this._disclaimerText;
    }

    setDisclaimerText(disclaimerText: string): void {
        this._disclaimerText = disclaimerText;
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
            DISCLAIMER,
            this.uniqueId,
            attributes,
            this._folded,
            this.disclaimerText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): DisclaimerCell {
        const kind = deserializeKind(text);
        if (kind !== DISCLAIMER) {
            throw new Error(`No "${DISCLAIMER}" cell is written as "${kind}"`);
        }
        const attributes = deserializeAttributes(text);
        const disclaimerText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const disclaimer = new DisclaimerCell(
            title,
            disclaimerText,
            folded,
            uniqueId,
        );
        return disclaimer;
    }
}
