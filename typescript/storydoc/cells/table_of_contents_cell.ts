import { Cell } from "../cell";
import {
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const TABLE_OF_CONTENTS = "contents";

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

    clone(): TableOfContentsCell {
        const clonedCell = new TableOfContentsCell(
            this._tableOfContentsText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const text = serializeCell(
            TABLE_OF_CONTENTS,
            this.uniqueId,
            {},
            this._folded,
            this.tableOfContentsText,
        );
        return text;
    }

    static deserialize(text: string): TableOfContentsCell {
        const tableOfContentsText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const tableOfContents = new TableOfContentsCell(tableOfContentsText, folded, uniqueId);
        return tableOfContents;
    }
}
