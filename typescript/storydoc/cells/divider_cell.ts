import { Cell } from "../cell";
import {
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const DIVIDER = "divider";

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

    clone(): DividerCell {
        const clonedCell = new DividerCell(
            this._dividerText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const text = serializeCell(
            DIVIDER,
            this.uniqueId,
            {},
            this._folded,
            this.dividerText,
        );
        return text;
    }

    static deserialize(text: string): DividerCell {
        const dividerText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const divider = new DividerCell(dividerText, folded, uniqueId);
        return divider;
    }
}
