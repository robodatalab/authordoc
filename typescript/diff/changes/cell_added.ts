import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { MARKDOWN } from "../../storydoc/cells/markdown_cell";
import {
    FOLDED,
    TRUE,
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    serializeCell,
} from "../../storydoc/parser";
import { Document } from "../../storydoc/storydoc";
import { ChangeMarker, type Suggestion } from "../../storydoc/suggestion";
import { CellRemoved } from "./cell_removed";

export const CELL_ADDED = "added";

const AT = "at";
const KIND = "kind";
const TEXT = "text";
const AFTER = "after-";

export class CellAdded implements AuthorDocChange {
    constructor(
        readonly cellIndex: number,
        readonly cell: Cell,
        readonly suggestion: Suggestion | undefined = undefined,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellAdded(this);
    }

    invert(): CellRemoved {
        const inverse = new CellRemoved(this.cellIndex, this.cell, this.suggestion);
        return inverse;
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const leadingCells = cellsBefore.slice(0, this.cellIndex);
        const trailingCells = cellsBefore.slice(this.cellIndex);
        const cells = [...leadingCells, this.cell, ...trailingCells];
        const suggestions = [...doc.suggestions];
        if (this.suggestion !== undefined) {
            suggestions.push(this.suggestion);
        }
        const updatedDocument = Document.fromCells(cells, doc.path, suggestions);
        return updatedDocument;
    }

    serialize(): string {
        const cellText = this.cell.serialize();
        const kind = deserializeKind(cellText);
        const header = deserializeAttributes(cellText);
        const folded = deserializeFolded(cellText);
        if (folded) {
            header[FOLDED] = TRUE;
        }
        const prefixedEntries = Object.entries(header).map(([name, value]) => [
            `${AFTER}${name}`,
            value,
        ]);
        const prefixedHeader = Object.fromEntries(prefixedEntries);
        const cellIndex = String(this.cellIndex);
        const source = deserializeSource(cellText);
        const changeMarker = new ChangeMarker(CELL_ADDED, {
            [AT]: cellIndex,
            [KIND]: kind,
            [TEXT]: source,
            ...prefixedHeader,
        });
        const text = changeMarker.serialize();
        return text;
    }

    static deserialize(text: string, cellId: string): CellAdded {
        const changeMarker = ChangeMarker.deserialize(text);
        const attributes = changeMarker.attributes;
        const cellIndex = Number(attributes[AT]);
        const kind = attributes[KIND] ?? MARKDOWN;
        const source = attributes[TEXT] ?? "";
        const headerEntries = Object.entries(attributes).flatMap(
            ([name, value]) =>
                name.startsWith(AFTER)
                    ? [[name.slice(AFTER.length), value]]
                    : [],
        );
        const header: Record<string, string> = Object.fromEntries(headerEntries);
        const folded = header[FOLDED] === TRUE;
        delete header[FOLDED];
        const cellText = serializeCell(kind, cellId, header, folded, source);
        const document = Document.deserialize(cellText);
        const documentCells = document.cells;
        const change = new CellAdded(cellIndex, documentCells[0]);
        return change;
    }
}
