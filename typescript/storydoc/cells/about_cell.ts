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
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(source, folded, uniqueId);
    }

    withSource(source: string): AboutCell {
        return new AboutCell(
            this.kdp,
            this.website,
            this.substack,
            this.portrait,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    withFolded(folded: boolean): AboutCell {
        return new AboutCell(
            this.kdp,
            this.website,
            this.substack,
            this.portrait,
            this.source,
            folded,
            this.uniqueId,
        );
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
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): AboutCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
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
            source,
            folded,
            uniqueId,
        );
        return about;
    }
}
