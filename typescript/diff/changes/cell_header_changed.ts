import type { AuthorDocChange } from "../author_doc_change";
import { register } from "../author_doc_change_registry";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    serializeCell,
} from "../../storydoc/parser";
import { Document } from "../../storydoc/storydoc";

const CELL_HEADER_CHANGED = "cell_header_changed";

const CHANGE = "change";
const HEADER_BEFORE = "header_before";
const HEADER_AFTER = "header_after";

@register
export class CellHeaderChanged implements AuthorDocChange {
    constructor(
        readonly headerBefore: Cell,
        readonly headerAfter: Cell,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellHeaderChanged(this);
    }

    invert(): CellHeaderChanged {
        return new CellHeaderChanged(this.headerAfter, this.headerBefore);
    }

    apply(doc: Document): Document {
        const cells = doc.cells.flatMap((cell) => {
            if (cell.uniqueId !== this.headerAfter.uniqueId) {
                return [cell];
            }
            const cellText = cell.serialize();
            const source = deserializeSource(cellText);
            const headerText = this.headerAfter.serialize();
            const kind = deserializeKind(headerText);
            const attributes = deserializeAttributes(headerText);
            const folded = deserializeFolded(headerText);
            const updatedCellText = serializeCell(kind, cell.uniqueId, attributes, folded, source);
            const updatedCellDocument = Document.deserialize(updatedCellText);
            const updatedCells = updatedCellDocument.cells;
            return updatedCells;
        });
        const updatedDocument = Document.fromCells(cells, doc.path);
        return updatedDocument;
    }

    serialize(): string {
        const headerTextBefore = this.headerBefore.serialize();
        const headerTextAfter = this.headerAfter.serialize();
        const fields = {
            [CHANGE]: CELL_HEADER_CHANGED,
            [HEADER_BEFORE]: headerTextBefore,
            [HEADER_AFTER]: headerTextAfter,
        };
        const text = JSON.stringify(fields);
        return text;
    }

    static deserialize(text: string): CellHeaderChanged {
        const fields = JSON.parse(text);
        if (fields === null || typeof fields !== "object") {
            throw new Error(`No "${CELL_HEADER_CHANGED}" change is written as ${text}`);
        }
        const changeKind = fields[CHANGE];
        const headerTextBefore = fields[HEADER_BEFORE];
        const headerTextAfter = fields[HEADER_AFTER];
        const isCellHeaderChanged =
            changeKind === CELL_HEADER_CHANGED &&
            typeof headerTextBefore === "string" &&
            typeof headerTextAfter === "string";
        if (!isCellHeaderChanged) {
            throw new Error(`No "${CELL_HEADER_CHANGED}" change is written as ${text}`);
        }
        const headerDocumentBefore = Document.deserialize(headerTextBefore);
        const headerDocumentAfter = Document.deserialize(headerTextAfter);
        const headerCellsBefore = headerDocumentBefore.cells;
        const headerCellsAfter = headerDocumentAfter.cells;
        if (headerCellsBefore.length === 0 || headerCellsAfter.length === 0) {
            throw new Error(`No "${CELL_HEADER_CHANGED}" change is written as ${text}`);
        }
        const headerBefore = headerCellsBefore[0];
        const headerAfter = headerCellsAfter[0];
        const change = new CellHeaderChanged(headerBefore, headerAfter);
        return change;
    }
}
