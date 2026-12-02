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

    clone(): NoteCell {
        const clonedCell = new NoteCell(
            this._noteText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const text = serializeCell(
            NOTE,
            this.uniqueId,
            {},
            this._folded,
            this.noteText,
        );
        return text;
    }

    static deserialize(text: string): NoteCell {
        const noteText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const note = new NoteCell(noteText, folded, uniqueId);
        return note;
    }
}
