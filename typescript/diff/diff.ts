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
import { ChangeMarker, Suggestion } from "../storydoc/suggestion";
import type { AuthorDocChange } from "./author_doc_change";
import { CELL_ADDED, CellAdded } from "./changes/cell_added";
import {
    CELL_HEADER_CHANGED,
    CellHeaderChanged,
} from "./changes/cell_header_changed";
import { CELL_REMOVED, CellRemoved } from "./changes/cell_removed";
import {
    CELL_SUGGESTION_CHANGED,
    CellSuggestionChanged,
} from "./changes/cell_suggestion_changed";
import {
    CELL_TEXT_CHANGED,
    CellTextChanged,
} from "./changes/cell_text_changed";
import { CELLS_MOVED, CellsMoved } from "./changes/cells_moved";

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
                const suggestionInLhs = lhs.suggestionFor(lhsCell.uniqueId);
                const removedCell = lhsCell.clone();
                const removed = new CellRemoved(cellIndex, removedCell, suggestionInLhs);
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
                const suggestionInRhs = rhs.suggestionFor(cellInRhs.uniqueId);
                const addedCell = cellInRhs.clone();
                const added = new CellAdded(cellIndex, addedCell, suggestionInRhs);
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

        const suggestedCellIds = new Set([
            ...lhs.suggestions.map((suggestion) => suggestion.cellId),
            ...rhs.suggestions.map((suggestion) => suggestion.cellId),
        ]);
        for (const cellId of suggestedCellIds) {
            if (!cellIdsInLhs.includes(cellId) || !cellIdsInRhs.includes(cellId)) {
                continue;
            }
            const lhsSuggestion = lhs.suggestionFor(cellId);
            const rhsSuggestion = rhs.suggestionFor(cellId);
            const lhsSuggestionStr = lhsSuggestion?.toString();
            const rhsSuggestionStr = rhsSuggestion?.toString();
            if (lhsSuggestionStr !== rhsSuggestionStr) {
                const cellSuggestionChanged = new CellSuggestionChanged(
                    cellId,
                    lhsSuggestion,
                    rhsSuggestion,
                );
                changes.push(cellSuggestionChanged);
            }
        }

        return new AuthorDocDiff(changes);
    }

    static fromSuggestion(sourceSuggestion: Suggestion): AuthorDocDiff {
        const changeTypes = new Map<
            string,
            { deserialize(text: string, cellId: string): AuthorDocChange }
        >([
            [CELL_ADDED, CellAdded],
            [CELL_REMOVED, CellRemoved],
            [CELLS_MOVED, CellsMoved],
            [CELL_HEADER_CHANGED, CellHeaderChanged],
            [CELL_TEXT_CHANGED, CellTextChanged],
            [CELL_SUGGESTION_CHANGED, CellSuggestionChanged],
        ]);
        const changes: AuthorDocChange[] = [];
        for (const changeMarker of sourceSuggestion.changeMarkers) {
            const changeType = changeTypes.get(changeMarker.change);
            if (changeType === undefined) {
                throw new Error(
                    `No change is written as "${changeMarker.change}"`,
                );
            }
            const changeText = changeMarker.serialize();
            const change = changeType.deserialize(
                changeText,
                sourceSuggestion.cellId,
            );
            changes.push(change);
        }
        const suggestionDiff = new AuthorDocDiff(changes);
        return suggestionDiff;
    }

    toSuggestion(cellId: string): Suggestion {
        const changeMarkers = this.changes.map((change) => {
            const changeText = change.serialize();
            const changeMarker = ChangeMarker.deserialize(changeText);
            return changeMarker;
        });
        const suggestion = new Suggestion(cellId, changeMarkers);
        return suggestion;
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
