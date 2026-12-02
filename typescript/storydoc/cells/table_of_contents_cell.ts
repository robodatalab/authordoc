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
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): TableOfContentsCell {
        return new TableOfContentsCell(
            source,
            this.folded,
            this.uniqueId,
        );
    }

    withFolded(folded: boolean): TableOfContentsCell {
        return new TableOfContentsCell(
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const text = serializeCell(
            TABLE_OF_CONTENTS,
            this.uniqueId,
            {},
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): TableOfContentsCell {
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const tableOfContents = new TableOfContentsCell(source, folded, uniqueId);
        return tableOfContents;
    }
}
