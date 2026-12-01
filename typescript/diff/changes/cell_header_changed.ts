import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { Document } from "../../storydoc/storydoc";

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
        const cells = doc.cells.map((cell) =>
            cell.uniqueId === this.headerAfter.uniqueId
                ? this.headerAfter.withSource(cell.source)
                : cell,
        );
        const applied = Document.fromCells(cells, doc.path, doc.suggestions);
        return applied;
    }
}
