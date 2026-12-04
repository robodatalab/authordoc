import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";
import { CellRemoved } from "./cell_removed";

const CELL_ADDED = "cell_added";

const CHANGE = "change";
const CELL_INDEX = "cell_index";
const CELL = "cell";

export class CellAdded implements AuthorDocChange {
    constructor(
        readonly cellIndex: number,
        readonly cell: Cell,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellAdded(this);
    }

    invert(): CellRemoved {
        const inverse = new CellRemoved(this.cellIndex, this.cell);
        return inverse;
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const leadingCells = cellsBefore.slice(0, this.cellIndex);
        const trailingCells = cellsBefore.slice(this.cellIndex);
        const cells = [...leadingCells, this.cell, ...trailingCells];
        const updatedDocument = Document.fromCells(cells, doc.path);
        return updatedDocument;
    }

    serialize(): string {
        const cellText = this.cell.serialize();
        const fields = {
            [CHANGE]: CELL_ADDED,
            [CELL_INDEX]: this.cellIndex,
            [CELL]: cellText,
        };
        const text = JSON.stringify(fields);
        return text;
    }

    static deserialize(text: string): CellAdded {
        const fields = JSON.parse(text);
        const changeKind = fields[CHANGE];
        if (changeKind !== CELL_ADDED) {
            throw new Error(`No "${CELL_ADDED}" change is written as "${changeKind}"`);
        }
        const cellIndex = fields[CELL_INDEX];
        const cellText = fields[CELL];
        const cellDocument = Document.deserialize(cellText);
        const cellDocumentCells = cellDocument.cells;
        const addedCell = cellDocumentCells[0];
        const change = new CellAdded(cellIndex, addedCell);
        return change;
    }
}
