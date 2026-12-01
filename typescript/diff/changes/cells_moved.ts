import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import { Document } from "../../storydoc/storydoc";

export class CellsMoved implements AuthorDocChange {
    constructor(
        readonly cellIdsBefore: readonly string[],
        readonly cellIdsAfter: readonly string[],
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellsMoved(this);
    }

    invert(): CellsMoved {
        return new CellsMoved(this.cellIdsAfter, this.cellIdsBefore);
    }

    apply(doc: Document): Document {
        const cellsBefore = doc.cells;
        const cells = this.cellIdsAfter.map((cellId) => {
            const cellMoved = cellsBefore.find((cell) => cell.uniqueId === cellId);
            if (cellMoved === undefined) {
                throw new Error(`Cell ${cellId} is not there to move`);
            }
            return cellMoved;
        });
        const applied = Document.fromCells(cells, doc.path, doc.suggestions);
        return applied;
    }
}
