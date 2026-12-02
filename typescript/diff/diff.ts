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
            const cellInLhs = lhs.cells[cellIndex];
            if (!cellIdsInRhs.includes(cellInLhs.uniqueId)) {
                const suggestionInLhs = lhs.suggestionFor(cellInLhs.uniqueId);
                const removed = new CellRemoved(cellIndex, cellInLhs, suggestionInLhs);
                changes.push(removed);
            }
        }

        const cellIdsBefore = cellIdsInLhs.filter((cellId) =>
            cellIdsInRhs.includes(cellId),
        );
        const cellIdsAfter = cellIdsInRhs.filter((cellId) =>
            cellIdsInLhs.includes(cellId),
        );
        const theyStandInTheSameOrder = cellIdsBefore.every(
            (cellId, standing) => cellId === cellIdsAfter[standing],
        );
        if (!theyStandInTheSameOrder) {
            changes.push(new CellsMoved(cellIdsBefore, cellIdsAfter));
        }

        for (const [cellIndex, cellInRhs] of rhs.cells.entries()) {
            const cellInLhs = lhs.cellWithId(cellInRhs.uniqueId);
            if (cellInLhs === undefined) {
                const suggestionInRhs = rhs.suggestionFor(cellInRhs.uniqueId);
                const added = new CellAdded(cellIndex, cellInRhs, suggestionInRhs);
                changes.push(added);
                continue;
            }
            const headerBefore = cellInLhs.withSource("");
            const headerAfter = cellInRhs.withSource("");
            const serializedHeaderBefore = headerBefore.serialize();
            const serializedHeaderAfter = headerAfter.serialize();
            if (serializedHeaderBefore !== serializedHeaderAfter) {
                changes.push(new CellHeaderChanged(headerBefore, headerAfter));
            }
            if (cellInLhs.source !== cellInRhs.source) {
                const cellTextChanged = CellTextChanged.between(
                    cellInRhs.uniqueId,
                    cellInLhs.source,
                    cellInRhs.source,
                );
                changes.push(cellTextChanged);
            }
        }

        const cellIdsSuggested = new Set([
            ...lhs.suggestions.map((suggestion) => suggestion.cellId),
            ...rhs.suggestions.map((suggestion) => suggestion.cellId),
        ]);
        for (const cellId of cellIdsSuggested) {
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

    static fromSuggestion(suggestion: Suggestion): AuthorDocDiff {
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
        for (const changeMarker of suggestion.changeMarkers) {
            const changeType = changeTypes.get(changeMarker.change);
            if (changeType === undefined) {
                throw new Error(
                    `No change is written as "${changeMarker.change}"`,
                );
            }
            const changeText = changeMarker.serialize();
            const change = changeType.deserialize(
                changeText,
                suggestion.cellId,
            );
            changes.push(change);
        }
        const fromTheSuggestion = new AuthorDocDiff(changes);
        return fromTheSuggestion;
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

    empty(): boolean {
        return this.changes.length === 0;
    }

    followedBy(diffsAfterIt: readonly AuthorDocDiff[]): AuthorDocDiff {
        const changesAfterIt = diffsAfterIt.flatMap((diff) => diff.changes);
        return new AuthorDocDiff([...this.changes, ...changesAfterIt]);
    }

    invert(): AuthorDocDiff {
        const changesInReverse = [...this.changes].reverse();
        const inverted = changesInReverse.map((change) => change.invert());
        return new AuthorDocDiff(inverted);
    }

    /**
     * The document with the changes made. This does NOT trigger the
     * synchronizers: nothing that points at the story's words is kept in step.
     * Use it only when applying the diff GUARANTEES the document stays
     * consistent, as undoing or redoing a diff taken between two consistent
     * documents does. Change a document otherwise with `Document.withCells` or
     * `Document.withCell`.
     */
    applyTheDiff(document: Document): Document {
        let applied = document;
        for (const change of this.changes) {
            applied = change.apply(applied);
        }
        return applied;
    }
}
