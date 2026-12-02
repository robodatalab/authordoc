import { Cell } from "../cell";
import {
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const NOTE = "note";

export class NoteCell extends Cell {
    constructor(
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): NoteCell {
        return new NoteCell(source, this.folded, this.uniqueId);
    }

    withFolded(folded: boolean): NoteCell {
        return new NoteCell(this.source, folded, this.uniqueId);
    }

    serialize(): string {
        const text = serializeCell(
            NOTE,
            this.uniqueId,
            {},
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): NoteCell {
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const note = new NoteCell(source, folded, uniqueId);
        return note;
    }
}
