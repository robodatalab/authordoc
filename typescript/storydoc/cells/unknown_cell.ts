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
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
        // Kept as a frozen copy, whatever record they come as, so that no one
        // changes them in place.
        this.attrs = Object.freeze({ ...attrs });
    }

    withSource(source: string): UnknownCell {
        return new UnknownCell(
            this.kind,
            this.attrs,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    withFolded(folded: boolean): UnknownCell {
        return new UnknownCell(
            this.kind,
            this.attrs,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const attributes = { ...this.attrs };
        const text = serializeCell(
            this.kind,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): UnknownCell {
        const kind = deserializeKind(text);
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const unknown = new UnknownCell(
            kind,
            attributes,
            source,
            folded,
            uniqueId,
        );
        return unknown;
    }
}
