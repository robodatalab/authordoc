import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";
import { CellAdded } from "./cell_added";

const CELL_REMOVED = "cell_removed";

const CHANGE = "change";
const CELL_INDEX = "cell_index";
const CELL = "cell";

export class CellRemoved implements AuthorDocChange {
    constructor(
        readonly cellIndex: number,
        readonly cell: Cell,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellRemoved(this);
    }

    invert(): CellAdded {
        const inverse = new CellAdded(this.cellIndex, this.cell);
        return inverse;
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const leadingCells = cellsBefore.slice(0, this.cellIndex);
        const trailingCells = cellsBefore.slice(this.cellIndex + 1);
        const cells = [...leadingCells, ...trailingCells];
        const updatedDocument = Document.fromCells(cells, doc.path);
        return updatedDocument;
    }

    serialize(): string {
        const cellText = this.cell.serialize();
        const fields = {
            [CHANGE]: CELL_REMOVED,
            [CELL_INDEX]: this.cellIndex,
            [CELL]: cellText,
        };
        const text = JSON.stringify(fields);
        return text;
    }

    static deserialize(text: string): CellRemoved {
        const fields = JSON.parse(text);
        const changeKind = fields[CHANGE];
        if (changeKind !== CELL_REMOVED) {
            throw new Error(`No "${CELL_REMOVED}" change is written as "${changeKind}"`);
        }
        const cellIndex = fields[CELL_INDEX];
        const cellText = fields[CELL];
        const cellDocument = Document.deserialize(cellText);
        const cellDocumentCells = cellDocument.cells;
        const removedCell = cellDocumentCells[0];
        const change = new CellRemoved(cellIndex, removedCell);
        return change;
    }
}
