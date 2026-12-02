import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const PART = "part";

const TITLE = "title";

export class PartCell extends Cell {
    constructor(
        readonly title: string = "",
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): PartCell {
        return new PartCell(
            this.title,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    setFolded(folded: boolean): PartCell {
        return new PartCell(
            this.title,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const allAttributes = { [TITLE]: this.title };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            PART,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): PartCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const part = new PartCell(
            title,
            source,
            folded,
            uniqueId,
        );
        return part;
    }
}
