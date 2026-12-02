/**
 * A story and the layout it is published in, in one human-readable file.
 *
 * The file is `<name>.author`, and it is markdown. What makes it a story document
 * is that the markdown is cut into cells, each opened by a marker that says what
 * the cell *is*:
 *
 *     <!-- cell: chapter title="The First Night" -->
 *
 *     The lantern had gone out again.
 *
 *     <!-- cell: image src="art/cover.jpg" full-page="yes" -->
 *
 * The marker is an HTML comment, so every reader that renders markdown renders the
 * document and shows none of the scaffolding, and every editor that opens text can
 * edit it. There is no custom editor a person is obliged to use — which is the
 * whole point of not being a notebook full of escaped JSON strings.
 *
 * Two properties are load-bearing:
 *
 * **The format is open.** A cell's type is any name, and this module knows nothing
 * about most of them. An unrecognised type is carried through parse and save
 * untouched, so a document written by a newer version — or by hand — survives a
 * round trip through an older one rather than losing the cells it could not name.
 *
 * **Plain markdown is already a story document.** A file with no markers at all
 * parses as one `markdown` cell holding the lot. Nothing has to be converted, and a
 * document whose markers are all deleted is still the story.
 *
 * The one ambiguity worth naming: a line inside a cell that itself looks like a
 * marker opens a new cell. Markdown has the same bargain with fences.
 */

import {
    CHANGE_MARKER,
    MARKER,
    SUGGESTION_MARKER,
    deserializeKind,
} from "./parser";
import { Cell, splitlines } from "./cell";
import { ABOUT, AboutCell } from "./cells/about_cell";
import { BLURB, BlurbCell } from "./cells/blurb_cell";
import { CHAPTER, ChapterCell } from "./cells/chapter_cell";
import { CHARACTER, CharacterCell } from "./cells/character_cell";
import { DISCLAIMER, DisclaimerCell } from "./cells/disclaimer_cell";
import { DIVIDER, DividerCell } from "./cells/divider_cell";
import { IMAGE, ImageCell } from "./cells/image_cell";
import { MARKDOWN, MarkdownCell } from "./cells/markdown_cell";
import { NOTE, NoteCell } from "./cells/note_cell";
import { PART, PartCell } from "./cells/part_cell";
import { PLACE, PlaceCell } from "./cells/place_cell";
import { PLOT, PlotCell } from "./cells/plot_cell";
import { RECAP, RecapCell } from "./cells/recap_cell";
import {
    SALIENT_CONCEPT,
    SalientConceptCell,
} from "./cells/salient_concept_cell";
import {
    TABLE_OF_CONTENTS,
    TableOfContentsCell,
} from "./cells/table_of_contents_cell";
import { TITLE_PAGE, TitlePageCell } from "./cells/title_page_cell";
import { UnknownCell } from "./cells/unknown_cell";
import { Suggestion } from "./suggestion";

export const EXTENSION = ".author";

/** An .author document */
export class Document {
    private _cells: readonly Cell[];
    private _suggestions: readonly Suggestion[];

    constructor(
        documentCells: readonly Cell[],
        private readonly _path: string | null = null,
        suggestions: readonly Suggestion[] = [],
    ) {
        this._cells = [...documentCells];
        this._suggestions = [...suggestions];
        const orphanSuggestion = this._suggestions.find(
            (suggestion) => this.cellWithId(suggestion.cellId) === undefined,
        );
        if (orphanSuggestion !== undefined) {
            throw new Error(
                `The suggestion is for cell ${orphanSuggestion.cellId}, which the document does not have`,
            );
        }
    }

    static deserialize(text: string, path: string | null = null): Document {
        const deserializedCells = deserializeCells(text);
        const deserializedSuggestions = deserializeSuggestions(text);
        const document = new Document(
            deserializedCells,
            path,
            deserializedSuggestions,
        );
        return document;
    }

    /**
     * A new document made of `cells`, in their order. The cells are written out
     * and read back, so every cell is as a fresh read of the file gives it, with
     * the lines it is written on.
     */
    static fromCells(
        documentCells: readonly Cell[],
        path: string | null = null,
        suggestions: readonly Suggestion[] = [],
    ): Document {
        const document = new Document(documentCells, path, suggestions);
        const serialized = document.serialize();
        const roundTrippedDocument = Document.deserialize(serialized, path);
        return roundTrippedDocument;
    }

    get path(): string | null {
        return this._path;
    }

    /** The cells, in their order: a copy, so changing it changes no document. */
    get cells(): readonly Cell[] {
        const cellsCopy = [...this._cells];
        return cellsCopy;
    }

    /** @deprecated Use `serialize()`. */
    get text(): string {
        const serialized = this.serialize();
        return serialized;
    }

    serialize(): string {
        const parts: string[] = [];
        for (const cell of this._cells) {
            const cellText = cell.serialize();
            parts.push(cellText);
            parts.push("");
            const suggestion = this.suggestionFor(cell.uniqueId);
            if (suggestion !== undefined) {
                const suggestionText = suggestion.serialize();
                parts.push(suggestionText);
                parts.push("");
            }
        }
        const cellIds = this._cells.map((cell) => cell.uniqueId);
        const orphanSuggestions = this._suggestions.filter(
            (suggestion) => !cellIds.includes(suggestion.cellId),
        );
        for (const suggestion of orphanSuggestions) {
            const suggestionText = suggestion.serialize();
            parts.push(suggestionText);
            parts.push("");
        }
        const serialized = parts.join("\n");
        return serialized;
    }

    get suggestions(): readonly Suggestion[] {
        const suggestions = [...this._suggestions];
        return suggestions;
    }

    suggestionFor(cellId: string): Suggestion | undefined {
        return this._suggestions.find(
            (suggestion) => suggestion.cellId === cellId,
        );
    }

    get lines(): string[] {
        const serialized = this.serialize();
        return splitlines(serialized);
    }

    cellWithId(cellId: string): Cell | undefined {
        return this._cells.find((cell) => cell.uniqueId === cellId);
    }

    /**
     * The first cell of `cellType` whose kind is `kind`; undefined when the
     * document has no such cell.
     */
    getCell(
        cellType: abstract new (...args: never[]) => Cell,
        kind: string,
    ): Cell | undefined {
        for (const cell of this._cells) {
            const cellText = cell.serialize();
            const cellKind = deserializeKind(cellText);
            if (cell instanceof cellType && cellKind === kind) {
                return cell;
            }
        }
        return undefined;
    }

    /**
     * A new document made of `cells`, in their order: a cell with a new id is
     * added where it stands, and a cell left out is removed. No document is
     * changed: the one you hold stays as it is.
     */
    withCells(documentCells: readonly Cell[]): Document {
        const remainingSuggestions = this._suggestions.filter(
            (suggestion) =>
                documentCells.some((cell) => cell.uniqueId === suggestion.cellId),
        );
        const newDocument = Document.fromCells(
            documentCells,
            this._path,
            remainingSuggestions,
        );
        return newDocument;
    }

    /**
     * A new document with `cell` in the place of the cell with its id.
     */
    withCell(cell: Cell): Document {
        const updatedCells = this._cells.map((existingCell) =>
            existingCell.uniqueId === cell.uniqueId ? cell : existingCell,
        );
        const updatedDocument = this.withCells(updatedCells);
        return updatedDocument;
    }

    withSuggestion(suggestion: Suggestion): Document {
        const otherSuggestions = this._suggestions.filter(
            (existingSuggestion) => existingSuggestion.cellId !== suggestion.cellId,
        );
        const updatedDocument = Document.fromCells(this._cells, this._path, [
            ...otherSuggestions,
            suggestion,
        ]);
        return updatedDocument;
    }

    withoutSuggestion(cellId: string): Document {
        const otherSuggestions = this._suggestions.filter(
            (existingSuggestion) => existingSuggestion.cellId !== cellId,
        );
        const updatedDocument = Document.fromCells(
            this._cells,
            this._path,
            otherSuggestions,
        );
        return updatedDocument;
    }

    toString(): string {
        return this.serialize();
    }
}

function deserializeCells(text: string): Cell[] {
    const cellTypes = new Map<string, { deserialize(text: string): Cell }>([
        [MARKDOWN, MarkdownCell],
        [CHAPTER, ChapterCell],
        [PART, PartCell],
        [DIVIDER, DividerCell],
        [TITLE_PAGE, TitlePageCell],
        [IMAGE, ImageCell],
        [TABLE_OF_CONTENTS, TableOfContentsCell],
        [DISCLAIMER, DisclaimerCell],
        [ABOUT, AboutCell],
        [BLURB, BlurbCell],
        [NOTE, NoteCell],
        [RECAP, RecapCell],
        [SALIENT_CONCEPT, SalientConceptCell],
        [PLOT, PlotCell],
        [CHARACTER, CharacterCell],
        [PLACE, PlaceCell],
    ]);
    const deserializedCells: Cell[] = [];
    let cellLines: string[] = [];

    function close(): void {
        if (cellLines.length > 0) {
            const cellText = cellLines.join("\n");
            const kind = deserializeKind(cellText);
            const cellType = cellTypes.get(kind) ?? UnknownCell;
            const cell = cellType.deserialize(cellText);
            deserializedCells.push(cell);
        }
    }

    for (const line of text.split("\n")) {
        if (SUGGESTION_MARKER.test(line)) {
            close();
            cellLines = [];
            continue;
        }
        if (!MARKER.test(line)) {
            if (cellLines.length > 0) {
                cellLines.push(line);
            }
            continue;
        }
        close();
        cellLines = [line];
    }
    close();
    return deserializedCells;
}

function deserializeSuggestions(text: string): Suggestion[] {
    const deserializedSuggestions: Suggestion[] = [];
    let suggestionLines: string[] = [];

    function close(): void {
        if (suggestionLines.length > 0) {
            const suggestionText = suggestionLines.join("\n");
            const suggestion = Suggestion.deserialize(suggestionText);
            deserializedSuggestions.push(suggestion);
        }
    }

    for (const line of text.split("\n")) {
        if (SUGGESTION_MARKER.test(line)) {
            close();
            suggestionLines = [line];
            continue;
        }
        if (CHANGE_MARKER.test(line) && suggestionLines.length > 0) {
            suggestionLines.push(line);
            continue;
        }
        if (line.trim() !== "") {
            close();
            suggestionLines = [];
        }
    }
    close();
    return deserializedSuggestions;
}
