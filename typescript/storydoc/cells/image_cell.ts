import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const IMAGE = "image";

const SRC = "src";
const FULL_PAGE = "full-page";
const NO = "no";

export class ImageCell extends Cell {
    constructor(
        readonly src: string = "",
        readonly fullPage: boolean = true,
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): ImageCell {
        return new ImageCell(
            this.src,
            this.fullPage,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    setFolded(folded: boolean): ImageCell {
        return new ImageCell(
            this.src,
            this.fullPage,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const fullPage = this.fullPage ? "" : NO;
        const allAttributes = { [SRC]: this.src, [FULL_PAGE]: fullPage };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            IMAGE,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): ImageCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const src = attributes[SRC] ?? "";
        const fullPage = attributes[FULL_PAGE] !== NO;
        const image = new ImageCell(
            src,
            fullPage,
            source,
            folded,
            uniqueId,
        );
        return image;
    }
}
