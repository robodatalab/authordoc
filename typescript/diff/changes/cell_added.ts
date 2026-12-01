import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";
import type { Suggestion } from "../../storydoc/suggestion";
import { CellRemoved } from "./cell_removed";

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
        const inverted = new CellRemoved(this.cellIndex, this.cell, this.suggestion);
        return inverted;
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const cellsAbove = cellsBefore.slice(0, this.cellIndex);
        const cellsBelow = cellsBefore.slice(this.cellIndex);
        const cells = [...cellsAbove, this.cell, ...cellsBelow];
        const suggestions = [...doc.suggestions];
        if (this.suggestion !== undefined) {
            suggestions.push(this.suggestion);
        }
        const applied = Document.fromCells(cells, doc.path, suggestions);
        return applied;
    }
}
