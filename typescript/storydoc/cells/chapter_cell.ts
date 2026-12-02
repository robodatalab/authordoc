import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";

export const CHAPTER = "chapter";

const TITLE = "title";

export class ChapterCell extends Cell {
    constructor(
        readonly title: string = "",
        private _chapterText: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
    }

    get chapterText(): string {
        return this._chapterText;
    }

    setChapterText(chapterText: string): void {
        this._chapterText = chapterText;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): ChapterCell {
        const clonedCell = new ChapterCell(
            this.title,
            this._chapterText,
            this._folded,
            this.uniqueId,
        );
        return clonedCell;
    }

    serialize(): string {
        const allAttributes = { [TITLE]: this.title };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            CHAPTER,
            this.uniqueId,
            attributes,
            this._folded,
            this.chapterText,
        );
        return text;
    }

    static deserialize(text: string): ChapterCell {
        const attributes = deserializeAttributes(text);
        const chapterText = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const chapter = new ChapterCell(
            title,
            chapterText,
            folded,
            uniqueId,
        );
        return chapter;
    }
}
