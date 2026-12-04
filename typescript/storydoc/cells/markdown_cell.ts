import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const MARKDOWN = "markdown";

@register(MARKDOWN)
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

    protected serializeImpl(): string {
        const text = serializeCell(
            MARKDOWN,
            this.uniqueId,
            {},
            this._folded,
            this.markdownText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): MarkdownCell {
        const kind = deserializeKind(text);
        if (kind !== MARKDOWN) {
            throw new Error(`No "${MARKDOWN}" cell is written as "${kind}"`);
        }
        const markdownText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const markdown = new MarkdownCell(markdownText, folded, uniqueId);
        return markdown;
    }
}
