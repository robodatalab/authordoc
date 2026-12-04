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

import { MARKER, deserializeKind } from "./parser";
import { Cell, splitlines } from "./cell";
import { registeredCellType } from "./cell_registry";
import "./cells";

export const EXTENSION = ".author";

/** An .author document */
export class Document {
    private _cells: readonly Cell[];

    constructor(
        documentCells: readonly Cell[],
        private readonly _path: string | null = null,
    ) {
        this._cells = [...documentCells];
    }

    static deserialize(text: string, path: string | null = null): Document {
        const deserializedCells = deserializeCells(text);
        const document = new Document(deserializedCells, path);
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
    ): Document {
        const document = new Document(documentCells, path);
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
        }
        const serialized = parts.join("\n");
        return serialized;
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

    setCells(documentCells: readonly Cell[]): void {
        this._cells = [...documentCells];
    }

    setCell(cell: Cell): void {
        const updatedCells = this._cells.map((existingCell) =>
            existingCell.uniqueId === cell.uniqueId ? cell : existingCell,
        );
        this._cells = updatedCells;
    }

    clone(): Document {
        const clonedCells = this._cells.map((cell) => cell.clone());
        const clonedDocument = new Document(clonedCells, this._path);
        return clonedDocument;
    }

    toString(): string {
        return this.serialize();
    }
}

function deserializeCells(text: string): Cell[] {
    const deserializedCells: Cell[] = [];
    let cellLines: string[] = [];

    function close(): void {
        if (cellLines.length > 0) {
            const cellText = cellLines.join("\n");
            const cell = deserializeCell(cellText);
            deserializedCells.push(cell);
        }
    }

    for (const line of text.split("\n")) {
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

function deserializeCell(cellText: string): Cell {
    const kind = deserializeKind(cellText);
    const cellType = registeredCellType(kind);
    if (cellType === undefined) {
        throw new Error(`No registered cell is written as "${kind}"`);
    }
    const deserializedCell = cellType.deserialize(cellText);
    return deserializedCell;
}
