import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const CHAPTER = "chapter";

const TITLE = "title";

export class ChapterCell extends Cell {
    constructor(
        readonly title: string = "",
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): ChapterCell {
        return new ChapterCell(
            this.title,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    withFolded(folded: boolean): ChapterCell {
        return new ChapterCell(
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
            CHAPTER,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): ChapterCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const chapter = new ChapterCell(
            title,
            source,
            folded,
            uniqueId,
        );
        return chapter;
    }
}
