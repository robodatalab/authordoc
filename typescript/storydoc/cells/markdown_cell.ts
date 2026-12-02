import { Cell } from "../cell";
import {
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const MARKDOWN = "markdown";

export class MarkdownCell extends Cell {
    constructor(
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): MarkdownCell {
        return new MarkdownCell(source, this.folded, this.uniqueId);
    }

    setFolded(folded: boolean): MarkdownCell {
        return new MarkdownCell(this.source, folded, this.uniqueId);
    }

    serialize(): string {
        const text = serializeCell(
            MARKDOWN,
            this.uniqueId,
            {},
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): MarkdownCell {
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const markdown = new MarkdownCell(source, folded, uniqueId);
        return markdown;
    }
}
