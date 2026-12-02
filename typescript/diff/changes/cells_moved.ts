import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import { Document } from "../../storydoc/storydoc";
import { ChangeMarker } from "../../storydoc/suggestion";

export const CELLS_MOVED = "moved";

const CELL_IDS_BEFORE = "before";
const CELL_IDS_AFTER = "after";
const CELL_IDS_SEPARATOR = ",";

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
        const updatedDocument = Document.fromCells(cells, doc.path, doc.suggestions);
        return updatedDocument;
    }

    serialize(): string {
        const cellIdsBefore = this.cellIdsBefore.join(CELL_IDS_SEPARATOR);
        const cellIdsAfter = this.cellIdsAfter.join(CELL_IDS_SEPARATOR);
        const changeMarker = new ChangeMarker(CELLS_MOVED, {
            [CELL_IDS_BEFORE]: cellIdsBefore,
            [CELL_IDS_AFTER]: cellIdsAfter,
        });
        const text = changeMarker.serialize();
        return text;
    }

    static deserialize(text: string, _cellId: string): CellsMoved {
        const changeMarker = ChangeMarker.deserialize(text);
        const attributes = changeMarker.attributes;
        const serializedCellIdsBefore = attributes[CELL_IDS_BEFORE] ?? "";
        const serializedCellIdsAfter = attributes[CELL_IDS_AFTER] ?? "";
        const cellIdsBefore = serializedCellIdsBefore.split(CELL_IDS_SEPARATOR);
        const cellIdsAfter = serializedCellIdsAfter.split(CELL_IDS_SEPARATOR);
        const change = new CellsMoved(cellIdsBefore, cellIdsAfter);
        return change;
    }
}
