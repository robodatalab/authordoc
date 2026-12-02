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

    protected serializeImpl(): string {
        const text = serializeCell(
            BLURB,
            this.uniqueId,
            {},
            this._folded,
            this.blurbText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): BlurbCell {
        const blurbText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const blurb = new BlurbCell(blurbText, folded, uniqueId);
        return blurb;
    }
}
