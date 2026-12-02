import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const ABOUT = "about";

const KDP = "kdp";
const WEBSITE = "website";
const SUBSTACK = "substack";
const PORTRAIT = "portrait";

export class AboutCell extends Cell {
    constructor(
        readonly kdp: string = "",
        readonly website: string = "",
        readonly substack: string = "",
        readonly portrait: string = "",
        private _authorsBio: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get authorsBio(): string {
        return this._authorsBio;
    }

    setAuthorsBio(authorsBio: string): void {
        this._authorsBio = authorsBio;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): AboutCell {
        const clonedCell = new AboutCell(
            this.kdp,
            this.website,
            this.substack,
            this.portrait,
            this._authorsBio,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const allAttributes = {
            [KDP]: this.kdp,
            [WEBSITE]: this.website,
            [SUBSTACK]: this.substack,
            [PORTRAIT]: this.portrait,
        };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            ABOUT,
            this.uniqueId,
            attributes,
            this._folded,
            this.authorsBio,
        );
        return text;
    }

    static deserialize(text: string): AboutCell {
        const attributes = deserializeAttributes(text);
        const authorsBio = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const kdp = attributes[KDP] ?? "";
        const website = attributes[WEBSITE] ?? "";
        const substack = attributes[SUBSTACK] ?? "";
        const portrait = attributes[PORTRAIT] ?? "";
        const about = new AboutCell(
            kdp,
            website,
            substack,
            portrait,
            authorsBio,
            folded,
            uniqueId,
        );
        return about;
    }
}
