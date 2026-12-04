import type { Cell } from "../storydoc/cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../storydoc/parser";
import { Document } from "../storydoc/storydoc";
import type { AuthorDocChange } from "./author_doc_change";
import { registeredChangeTypes } from "./author_doc_change_registry";
import { CellAdded } from "./changes/cell_added";
import { CellHeaderChanged } from "./changes/cell_header_changed";
import { CellRemoved } from "./changes/cell_removed";
import { CellTextChanged } from "./changes/cell_text_changed";
import { CellsMoved } from "./changes/cells_moved";

export class AuthorDocDiff {
    constructor(readonly changes: readonly AuthorDocChange[]) {}

    static diff(lhs: Document, rhs: Document): AuthorDocDiff {
        const changes: AuthorDocChange[] = [];
        const cellIdsInLhs = lhs.cells.map((cell) => cell.uniqueId);
        const cellIdsInRhs = rhs.cells.map((cell) => cell.uniqueId);

        for (
            let cellIndex = lhs.cells.length - 1;
            cellIndex >= 0;
            cellIndex--
        ) {
            const lhsCell = lhs.cells[cellIndex];
            if (!cellIdsInRhs.includes(lhsCell.uniqueId)) {
                const removedCell = lhsCell.clone();
                const removed = new CellRemoved(cellIndex, removedCell);
                changes.push(removed);
            }
        }

        const cellIdsBefore = cellIdsInLhs.filter((cellId) =>
            cellIdsInRhs.includes(cellId),
        );
        const cellIdsAfter = cellIdsInRhs.filter((cellId) =>
            cellIdsInLhs.includes(cellId),
        );
        const isSameOrder = cellIdsBefore.every(
            (cellId, index) => cellId === cellIdsAfter[index],
        );
        if (!isSameOrder) {
            changes.push(new CellsMoved(cellIdsBefore, cellIdsAfter));
        }

        for (const [cellIndex, cellInRhs] of rhs.cells.entries()) {
            const cellInLhs = lhs.cellWithId(cellInRhs.uniqueId);
            if (cellInLhs === undefined) {
                const addedCell = cellInRhs.clone();
                const added = new CellAdded(cellIndex, addedCell);
                changes.push(added);
                continue;
            }
            const serializedCellInLhs = cellInLhs.serialize();
            const serializedCellInRhs = cellInRhs.serialize();
            const headerBefore = deserializeHeader(serializedCellInLhs);
            const headerAfter = deserializeHeader(serializedCellInRhs);
            const serializedHeaderBefore = headerBefore.serialize();
            const serializedHeaderAfter = headerAfter.serialize();
            if (serializedHeaderBefore !== serializedHeaderAfter) {
                changes.push(new CellHeaderChanged(headerBefore, headerAfter));
            }
            const sourceInLhs = deserializeSource(serializedCellInLhs);
            const sourceInRhs = deserializeSource(serializedCellInRhs);
            if (sourceInLhs !== sourceInRhs) {
                const cellTextChanged = CellTextChanged.fromTexts(
                    cellInRhs.uniqueId,
                    sourceInLhs,
                    sourceInRhs,
                );
                changes.push(cellTextChanged);
            }
        }

        return new AuthorDocDiff(changes);
    }

    serialize(): string {
        const serializedChanges = this.changes.map((change) => change.serialize());
        const changesFields = serializedChanges.map((serializedChange) => JSON.parse(serializedChange));
        const text = JSON.stringify(changesFields);
        return text;
    }

    static deserialize(text: string): AuthorDocDiff {
        const changesFields = JSON.parse(text);
        if (!Array.isArray(changesFields)) {
            throw new Error(`No diff is written as ${text}`);
        }
        const changes = changesFields.map((changeFields) => {
            const changeText = JSON.stringify(changeFields);
            const change = deserializeChange(changeText);
            return change;
        });
        const documentDiff = new AuthorDocDiff(changes);
        return documentDiff;
    }

    isEmpty(): boolean {
        return this.changes.length === 0;
    }

    concat(otherDiffs: readonly AuthorDocDiff[]): AuthorDocDiff {
        const otherChanges = otherDiffs.flatMap((diff) => diff.changes);
        return new AuthorDocDiff([...this.changes, ...otherChanges]);
    }

    invert(): AuthorDocDiff {
        const changesInReverse = [...this.changes].reverse();
        const inverse = changesInReverse.map((change) => change.invert());
        return new AuthorDocDiff(inverse);
    }

    /**
     * The document with the changes made. This does NOT trigger the
     * synchronizers: nothing that points at the story's words is kept in step.
     * Use it only when applying the diff GUARANTEES the document stays
     * consistent, as undoing or redoing a diff taken between two consistent
     * documents does. Change a document otherwise with `Document.setCells` or
     * `Document.setCell`.
     */
    apply(document: Document): Document {
        let updatedDocument = document.clone();
        for (const change of this.changes) {
            updatedDocument = change.apply(updatedDocument);
        }
        return updatedDocument;
    }
}

function deserializeHeader(cellText: string): Cell {
    const kind = deserializeKind(cellText);
    const uniqueId = deserializeUniqueId(cellText);
    const attributes = deserializeAttributes(cellText);
    const folded = deserializeFolded(cellText);
    const headerText = serializeCell(kind, uniqueId, attributes, folded, "");
    const headerDocument = Document.deserialize(headerText);
    const headerCells = headerDocument.cells;
    return headerCells[0];
}

function deserializeChange(changeText: string): AuthorDocChange {
    const changeTypes = registeredChangeTypes();
    for (const changeType of changeTypes) {
        try {
            const change = changeType.deserialize(changeText);
            return change;
        } catch {
            continue;
        }
    }
    throw new Error(`No registered change can deserialize ${changeText}`);
}
