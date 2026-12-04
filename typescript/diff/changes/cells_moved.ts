import type { AuthorDocChange } from "../author_doc_change";
import { register } from "../author_doc_change_registry";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import { Document } from "../../storydoc/storydoc";

const CELLS_MOVED = "cells_moved";

const CHANGE = "change";
const CELL_IDS_BEFORE = "cell_ids_before";
const CELL_IDS_AFTER = "cell_ids_after";

@register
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
            const movedCell = cellsBefore.find((cell) => cell.uniqueId === cellId);
            if (movedCell === undefined) {
                throw new Error(`Cell ${cellId} is not there to move`);
            }
            return movedCell;
        });
        const updatedDocument = Document.fromCells(cells, doc.path);
        return updatedDocument;
    }

    serialize(): string {
        const fields = {
            [CHANGE]: CELLS_MOVED,
            [CELL_IDS_BEFORE]: this.cellIdsBefore,
            [CELL_IDS_AFTER]: this.cellIdsAfter,
        };
        const text = JSON.stringify(fields);
        return text;
    }

    static deserialize(text: string): CellsMoved {
        const fields = JSON.parse(text);
        if (fields === null || typeof fields !== "object") {
            throw new Error(`No "${CELLS_MOVED}" change is written as ${text}`);
        }
        const changeKind = fields[CHANGE];
        const cellIdsBefore = fields[CELL_IDS_BEFORE];
        const cellIdsAfter = fields[CELL_IDS_AFTER];
        const isCellsMoved =
            changeKind === CELLS_MOVED &&
            Array.isArray(cellIdsBefore) &&
            Array.isArray(cellIdsAfter) &&
            [...cellIdsBefore, ...cellIdsAfter].every((cellId) => typeof cellId === "string");
        if (!isCellsMoved) {
            throw new Error(`No "${CELLS_MOVED}" change is written as ${text}`);
        }
        const change = new CellsMoved(cellIdsBefore, cellIdsAfter);
        return change;
    }
}
