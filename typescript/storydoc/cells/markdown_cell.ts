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
        private _markdownText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get markdownText(): string {
        return this._markdownText;
    }

    setMarkdownText(markdownText: string): void {
        this._markdownText = markdownText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): MarkdownCell {
        const clonedCell = new MarkdownCell(
            this._markdownText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const text = serializeCell(
            MARKDOWN,
            this.uniqueId,
            {},
            this._folded,
            this.markdownText,
        );
        return text;
    }

    static deserialize(text: string): MarkdownCell {
        const markdownText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const markdown = new MarkdownCell(markdownText, folded, uniqueId);
        return markdown;
    }
}
