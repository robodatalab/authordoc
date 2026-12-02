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
        private _imageText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get imageText(): string {
        return this._imageText;
    }

    setImageText(imageText: string): void {
        this._imageText = imageText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): ImageCell {
        const clonedCell = new ImageCell(
            this.src,
            this.fullPage,
            this._imageText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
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
            this._folded,
            this.imageText,
        );
        return text;
    }

    static deserialize(text: string): ImageCell {
        const attributes = deserializeAttributes(text);
        const imageText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const src = attributes[SRC] ?? "";
        const fullPage = attributes[FULL_PAGE] !== NO;
        const image = new ImageCell(
            src,
            fullPage,
            imageText,
            folded,
            uniqueId,
        );
        return image;
    }
}
