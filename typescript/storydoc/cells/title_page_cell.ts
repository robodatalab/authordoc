import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const TITLE_PAGE = "title-page";

const TITLE = "title";
const SUBTITLE = "subtitle";
const AUTHOR = "author";
const PUBLISHER = "publisher";
const DATE = "date";
const VERSION = "version";
const ISBN = "isbn";
const COVER_DESIGNER = "cover-designer";
const LANGUAGE = "language";

export class TitlePageCell extends Cell {
    constructor(
        readonly title: string = "",
        readonly subtitle: string = "",
        readonly author: string = "",
        readonly publisher: string = "",
        readonly date: string = "",
        readonly version: string = "",
        readonly isbn: string = "",
        readonly coverDesigner: string = "",
        readonly language: string = "",
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    setSource(source: string): TitlePageCell {
        return new TitlePageCell(
            this.title,
            this.subtitle,
            this.author,
            this.publisher,
            this.date,
            this.version,
            this.isbn,
            this.coverDesigner,
            this.language,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    setFolded(folded: boolean): TitlePageCell {
        return new TitlePageCell(
            this.title,
            this.subtitle,
            this.author,
            this.publisher,
            this.date,
            this.version,
            this.isbn,
            this.coverDesigner,
            this.language,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const allAttributes = {
            [TITLE]: this.title,
            [SUBTITLE]: this.subtitle,
            [AUTHOR]: this.author,
            [PUBLISHER]: this.publisher,
            [DATE]: this.date,
            [VERSION]: this.version,
            [ISBN]: this.isbn,
            [COVER_DESIGNER]: this.coverDesigner,
            [LANGUAGE]: this.language,
        };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            TITLE_PAGE,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): TitlePageCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const subtitle = attributes[SUBTITLE] ?? "";
        const author = attributes[AUTHOR] ?? "";
        const publisher = attributes[PUBLISHER] ?? "";
        const date = attributes[DATE] ?? "";
        const version = attributes[VERSION] ?? "";
        const isbn = attributes[ISBN] ?? "";
        const coverDesigner = attributes[COVER_DESIGNER] ?? "";
        const language = attributes[LANGUAGE] ?? "";
        const titlePage = new TitlePageCell(
            title,
            subtitle,
            author,
            publisher,
            date,
            version,
            isbn,
            coverDesigner,
            language,
            source,
            folded,
            uniqueId,
        );
        return titlePage;
    }
}
