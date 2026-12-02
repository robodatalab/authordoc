import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const DISCLAIMER = "disclaimer";

const TITLE = "title";

export class DisclaimerCell extends Cell {
    constructor(
        readonly title: string = "",
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): DisclaimerCell {
        return new DisclaimerCell(
            this.title,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    withFolded(folded: boolean): DisclaimerCell {
        return new DisclaimerCell(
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
            DISCLAIMER,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): DisclaimerCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const disclaimer = new DisclaimerCell(
            title,
            source,
            folded,
            uniqueId,
        );
        return disclaimer;
    }
}
