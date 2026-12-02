import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export class UnknownCell extends Cell {
    readonly attrs: Readonly<Record<string, string>>;

    constructor(
        readonly kind: string,
        attrs: Readonly<Record<string, string>> = {},
        private _bodyText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
        // Kept as a frozen copy, whatever record they come as, so that no one
        // changes them in place.
        this.attrs = Object.freeze({ ...attrs });
    }

    get bodyText(): string {
        return this._bodyText;
    }

    setBodyText(bodyText: string): void {
        this._bodyText = bodyText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): UnknownCell {
        const clonedCell = new UnknownCell(
            this.kind,
            this.attrs,
            this._bodyText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const attributes = { ...this.attrs };
        const text = serializeCell(
            this.kind,
            this.uniqueId,
            attributes,
            this._folded,
            this.bodyText,
        );
        return text;
    }

    static deserialize(text: string): UnknownCell {
        const kind = deserializeKind(text);
        const attributes = deserializeAttributes(text);
        const bodyText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const unknown = new UnknownCell(
            kind,
            attributes,
            bodyText,
            folded,
            uniqueId,
        );
        return unknown;
    }
}
