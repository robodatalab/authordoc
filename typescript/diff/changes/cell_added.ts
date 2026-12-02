import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";
import { CellRemoved } from "./cell_removed";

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
}
