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
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): DividerCell {
        return new DividerCell(source, this.folded, this.uniqueId);
    }

    withFolded(folded: boolean): DividerCell {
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
