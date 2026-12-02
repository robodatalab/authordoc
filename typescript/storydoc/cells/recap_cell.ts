import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const RECAP = "recap";

const DOCUMENTS = "documents";

export class RecapCell extends Cell {
    constructor(
        readonly documents: string = "",
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): RecapCell {
        return new RecapCell(
            this.documents,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    setFolded(folded: boolean): RecapCell {
        return new RecapCell(
            this.documents,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const allAttributes = { [DOCUMENTS]: this.documents };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            RECAP,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): RecapCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const documents = attributes[DOCUMENTS] ?? "";
        const recap = new RecapCell(
            documents,
            source,
            folded,
            uniqueId,
        );
        return recap;
    }
}
