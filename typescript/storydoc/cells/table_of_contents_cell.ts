import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const TABLE_OF_CONTENTS = "contents";

@register(TABLE_OF_CONTENTS)
export class TableOfContentsCell extends Cell {
    constructor(
        private _tableOfContentsText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get tableOfContentsText(): string {
        return this._tableOfContentsText;
    }

    setTableOfContentsText(tableOfContentsText: string): void {
        this._tableOfContentsText = tableOfContentsText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    protected serializeImpl(): string {
        const text = serializeCell(
            TABLE_OF_CONTENTS,
            this.uniqueId,
            {},
            this._folded,
            this.tableOfContentsText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): TableOfContentsCell {
        const kind = deserializeKind(text);
        if (kind !== TABLE_OF_CONTENTS) {
            throw new Error(`No "${TABLE_OF_CONTENTS}" cell is written as "${kind}"`);
        }
        const tableOfContentsText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const tableOfContents = new TableOfContentsCell(tableOfContentsText, folded, uniqueId);
        return tableOfContents;
    }
}
