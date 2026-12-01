import { markerFor } from "../parser";
import { Document } from "../storydoc/storydoc";
import { Suggestion } from "../storydoc/suggestion";
import { MarkerAttributes } from "../visitors/marker_attributes";
import type { AuthorDocChange } from "./author_doc_change";
import { ChangeMarkers, changeFromMarker } from "../parser/change_markers";
import { CellAdded } from "./changes/cell_added";
import { CellHeaderChanged } from "./changes/cell_header_changed";
import { CellRemoved } from "./changes/cell_removed";
import { CellSuggestionChanged } from "./changes/cell_suggestion_changed";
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

        const markerAttributes = new MarkerAttributes();
        for (const [cellIndex, cellInRhs] of rhs.cells.entries()) {
            const cellInLhs = lhs.cellWithId(cellInRhs.uniqueId);
            if (cellInLhs === undefined) {
                const suggestionInRhs = rhs.suggestionFor(cellInRhs.uniqueId);
                const added = new CellAdded(cellIndex, cellInRhs, suggestionInRhs);
                changes.push(added);
                continue;
            }
            const markerInLhs = markerFor(cellInLhs, markerAttributes);
            const markerInRhs = markerFor(cellInRhs, markerAttributes);
            if (markerInLhs !== markerInRhs) {
                const headerBefore = cellInLhs.withSource("");
                const headerAfter = cellInRhs.withSource("");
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
        const changes = suggestion.changeMarkers.map((changeMarker) =>
            changeFromMarker(changeMarker, suggestion.cellId),
        );
        const fromTheSuggestion = new AuthorDocDiff(changes);
        return fromTheSuggestion;
    }

    toSuggestion(cellId: string): Suggestion {
        const changeMarkersOf = new ChangeMarkers();
        const changeMarkers = this.changes.map((change) => change.accept(changeMarkersOf));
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
