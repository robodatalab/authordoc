import { Cell } from "../cell";
import {
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const BLURB = "blurb";

export class BlurbCell extends Cell {
    constructor(
        private _blurbText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get blurbText(): string {
        return this._blurbText;
    }

    setBlurbText(blurbText: string): void {
        this._blurbText = blurbText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): BlurbCell {
        const clonedCell = new BlurbCell(
            this._blurbText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const text = serializeCell(
            BLURB,
            this.uniqueId,
            {},
            this._folded,
            this.blurbText,
        );
        return text;
    }

    static deserialize(text: string): BlurbCell {
        const blurbText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const blurb = new BlurbCell(blurbText, folded, uniqueId);
        return blurb;
    }
}
