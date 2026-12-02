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
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): DividerCell {
        return new DividerCell(source, this.folded, this.uniqueId);
    }

    setFolded(folded: boolean): DividerCell {
        return new DividerCell(this.source, folded, this.uniqueId);
    }

    serialize(): string {
        const text = serializeCell(
            DIVIDER,
            this.uniqueId,
            {},
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): DividerCell {
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const divider = new DividerCell(source, folded, uniqueId);
        return divider;
    }
}
