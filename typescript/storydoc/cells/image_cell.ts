import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const IMAGE = "image";

const SRC = "src";
const FULL_PAGE = "full-page";
const NO = "no";

@register(IMAGE)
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

    protected serializeImpl(): string {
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

    protected static deserializeImpl(text: string): ImageCell {
        const kind = deserializeKind(text);
        if (kind !== IMAGE) {
            throw new Error(`No "${IMAGE}" cell is written as "${kind}"`);
        }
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
