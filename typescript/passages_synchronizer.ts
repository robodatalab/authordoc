import type { Cell } from "./storydoc/cell";
import { PlotCell } from "./storydoc/cells/plot_cell";
import { SalientConceptCell, SalientConceptReference } from "./storydoc/cells/salient_concept_cell";
import { StoryWordRange } from "./storydoc/cells/story_word_range";
import { AuthorDocDiff, CellRemoved, CellTextChanged } from "./diff";
import { PlotsIterator } from "./iterators/plots_iterator";
import { SalientConceptsIterator } from "./iterators/salient_concepts_iterator";
import { Document } from "./storydoc/storydoc";

interface PassageShift {
    cellId: string;
    start: number;
    removedEnd: number;
    writtenEnd: number;
    charactersOffset: number;
}

interface Passage {
    cellId: string;
    start: number;
    end: number;
}

/** Updates passage references from Plots and Salient Concepts in response to markdown changes. */
export function synchronizePassages(oldDocument: Document, newDocument: Document): AuthorDocDiff {
    const diff = AuthorDocDiff.diff(oldDocument, newDocument);

    const passageShifts: PassageShift[] = [];
    const removedCellIds = new Set<string>();
    for (const change of diff.changes) {
        if (change instanceof CellTextChanged) {
            const removedLength = change.textRemoved.length;
            const writtenLength = change.textWritten.length;
            const shift: PassageShift = {
                cellId: change.cellId,
                start: change.fromCharacter,
                removedEnd: change.fromCharacter + removedLength,
                writtenEnd: change.fromCharacter + writtenLength,
                charactersOffset: writtenLength - removedLength,
            };
            passageShifts.push(shift);
        }
        if (change instanceof CellRemoved) {
            removedCellIds.add(change.cell.uniqueId);
        }
    }

    const updatedCells = new Map<string, Cell>();
    const salientConcepts = new SalientConceptsIterator(newDocument);
    const plots = new PlotsIterator(newDocument);
    for (const cell of [...salientConcepts, ...plots]) {
        const oldCell = oldDocument.cellWithId(cell.uniqueId);
        const oldPassages = toPassages(oldCell);
        const passages = toPassages(cell);
        const deletedPassageIds: string[] = [];

        for (const [passageId, passage] of passages) {
            const oldPassage = oldPassages.get(passageId);
            if (!isSamePassage(passage, oldPassage)) {
                continue;
            }
            const updatedPassage = updatePassageLocation(passage, passageShifts);
            if (wasPassageDeleted(updatedPassage, removedCellIds)) {
                deletedPassageIds.push(passageId);
            }
        }
        const updatedCell = fromPassages(cell, passages, deletedPassageIds);
        updatedCells.set(cell.uniqueId, updatedCell);
    }

    const cellsOfUpdatedDocument = newDocument.cells.map((cell) => updatedCells.get(cell.uniqueId) ?? cell);
    const updatedDocument = Document.fromCells(cellsOfUpdatedDocument, newDocument.path, newDocument.suggestions);
    const passagesMovedDiff = AuthorDocDiff.diff(newDocument, updatedDocument);
    return passagesMovedDiff;
}

export function withSynchronizedPassages(oldDocument: Document, newDocument: Document): Document {
    const passagesMovedDiff = synchronizePassages(oldDocument, newDocument);
    const newDocumentWithUpdatedPassages = passagesMovedDiff.applyTheDiff(newDocument);
    return newDocumentWithUpdatedPassages;
}

function isSamePassage(passage: Passage, otherPassage: Passage | undefined): boolean {
    if (otherPassage === undefined) {
        return false;
    }
    return (
        passage.cellId === otherPassage.cellId &&
        passage.start === otherPassage.start &&
        passage.end === otherPassage.end
    );
}

function wasPassageDeleted(passage: Passage, removedCellIds: Set<string>): boolean {
    const cellWasRemoved = removedCellIds.has(passage.cellId);
    const textWasRemoved = passage.start === passage.end;
    return cellWasRemoved || textWasRemoved;
}

function updatePassageLocation(passage: Passage, passageShifts: readonly PassageShift[]): Passage {
    for (const shift of passageShifts) {
        if (passage.cellId === shift.cellId) {
            if (passage.start >= shift.removedEnd) {
                passage.start += shift.charactersOffset;
            } else if (passage.start > shift.start) {
                passage.start = shift.start;
            }
            if (passage.end > shift.removedEnd) {
                passage.end += shift.charactersOffset;
            } else if (passage.end > shift.start) {
                passage.end = shift.writtenEnd;
            }
        }
    }
    return passage;
}

function toPassages(cell: Cell | undefined): Map<string, Passage> {
    const ranges = new Map<string, StoryWordRange>();
    if (cell instanceof SalientConceptCell) {
        for (const reference of cell.references) {
            ranges.set(reference.referenceId, reference.storyWordRange);
        }
    }
    if (cell instanceof PlotCell) {
        for (const node of cell.nodes) {
            if (node.storyWordRange !== null) {
                ranges.set(node.nodeId, node.storyWordRange);
            }
        }
    }
    const passages = new Map<string, Passage>();
    for (const [passageId, storyWordRange] of ranges) {
        const passage: Passage = {
            cellId: storyWordRange.cellId,
            start: storyWordRange.start,
            end: storyWordRange.end,
        };
        passages.set(passageId, passage);
    }
    return passages;
}

function fromPassages(cell: Cell, passages: Map<string, Passage>, deletedPassageIds: readonly string[]): Cell {
    const ranges = new Map<string, StoryWordRange>();
    for (const [passageId, passage] of passages) {
        if (!deletedPassageIds.includes(passageId)) {
            const storyWordRange = new StoryWordRange(passage.cellId, passage.start, passage.end);
            ranges.set(passageId, storyWordRange);
        }
    }
    if (cell instanceof SalientConceptCell) {
        const references: SalientConceptReference[] = [];
        for (const [referenceId, storyWordRange] of ranges) {
            const reference = new SalientConceptReference(referenceId, storyWordRange);
            references.push(reference);
        }
        const concept = new SalientConceptCell(
            cell.title,
            references,
            cell.source,
            cell.folded,
            cell.at,
            cell.uniqueId,
        );
        return concept;
    }
    if (cell instanceof PlotCell) {
        const nodes = cell.nodes.map((node) => {
            const rangeOfNode = ranges.get(node.nodeId) ?? null;
            const nodeWithRange = node.withStoryWordRange(rangeOfNode);
            return nodeWithRange;
        });
        const plot = cell.withNodes(nodes);
        return plot;
    }
    return cell;
}
