import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";
import type { Suggestion } from "../../storydoc/suggestion";
import { CellAdded } from "./cell_added";

export class CellRemoved implements AuthorDocChange {
    constructor(
        readonly cellIndex: number,
        readonly cell: Cell,
        readonly suggestion: Suggestion | undefined = undefined,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellRemoved(this);
    }

    invert(): CellAdded {
        const inverted = new CellAdded(this.cellIndex, this.cell, this.suggestion);
        return inverted;
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const cellsAbove = cellsBefore.slice(0, this.cellIndex);
        const cellsBelow = cellsBefore.slice(this.cellIndex + 1);
        const cells = [...cellsAbove, ...cellsBelow];
        const cellIdsKept = cells.map((cell) => cell.uniqueId);
        const suggestionsOfTheCellsKept = doc.suggestions.filter((suggestion) =>
            cellIdsKept.includes(suggestion.cellId),
        );
        const applied = Document.fromCells(cells, doc.path, suggestionsOfTheCellsKept);
        return applied;
    }
}
