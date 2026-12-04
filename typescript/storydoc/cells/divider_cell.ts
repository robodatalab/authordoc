import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const DIVIDER = "divider";

@register(DIVIDER)
export class DividerCell extends Cell {
    constructor(
        private _dividerText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get dividerText(): string {
        return this._dividerText;
    }

    setDividerText(dividerText: string): void {
        this._dividerText = dividerText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    protected serializeImpl(): string {
        const text = serializeCell(
            DIVIDER,
            this.uniqueId,
            {},
            this._folded,
            this.dividerText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): DividerCell {
        const kind = deserializeKind(text);
        if (kind !== DIVIDER) {
            throw new Error(`No "${DIVIDER}" cell is written as "${kind}"`);
        }
        const dividerText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const divider = new DividerCell(dividerText, folded, uniqueId);
        return divider;
    }
}
