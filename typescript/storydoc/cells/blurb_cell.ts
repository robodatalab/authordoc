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
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): BlurbCell {
        return new BlurbCell(source, this.folded, this.uniqueId);
    }

    setFolded(folded: boolean): BlurbCell {
        return new BlurbCell(this.source, folded, this.uniqueId);
    }

    serialize(): string {
        const text = serializeCell(
            BLURB,
            this.uniqueId,
            {},
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): BlurbCell {
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const blurb = new BlurbCell(source, folded, uniqueId);
        return blurb;
    }
}
