import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const NOTE = "note";

@register(NOTE)
export class NoteCell extends Cell {
    constructor(
        private _noteText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get noteText(): string {
        return this._noteText;
    }

    setNoteText(noteText: string): void {
        this._noteText = noteText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    protected serializeImpl(): string {
        const text = serializeCell(
            NOTE,
            this.uniqueId,
            {},
            this._folded,
            this.noteText,
        );
        return text;
    }

    protected static deserializeImpl(text: string): NoteCell {
        const kind = deserializeKind(text);
        if (kind !== NOTE) {
            throw new Error(`No "${NOTE}" cell is written as "${kind}"`);
        }
        const noteText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const note = new NoteCell(noteText, folded, uniqueId);
        return note;
    }
}
