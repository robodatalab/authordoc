import type { Cell } from "./cells/cell";
import { PlotCell } from "./cells/plot_cell";
import { SalientConceptCell, SalientConceptReference } from "./cells/salient_concept_cell";
import { StoryWordRange } from "./cells/story_word_range";
import { CellTextChanged } from "./changes/cell_text_changed";
import { AuthorDocDiff } from "./diff";
import { StoryWordsIterator } from "./iterators/story_words_iterator";
import { Document } from "./storydoc";

/** Updates passage references from Plots and Salient Concepts in response to markdown changes. */
export function synchronizePassages(oldDocument: Document, newDocument: Document): AuthorDocDiff {
    const diff = AuthorDocDiff.diff(oldDocument, newDocument);
    const textChanges = new Map<string, CellTextChanged>();
    for (const change of diff.changes) {
        if (change instanceof CellTextChanged) {
            textChanges.set(change.cellId, change);
        }
    }
    const oldStoryWords = new StoryWordsIterator(oldDocument);
    const newStoryWords = new StoryWordsIterator(newDocument);

    const updatedCells = new Map<string, Cell>();
    for (const cell of [...newDocument.salientConcepts(), ...newDocument.plots()]) {
        const oldCell = oldDocument.cellWithId(cell.uniqueId);
        const oldPassages = passagesOf(oldCell);
        const passages = passagesOf(cell);
        for (const [passageId, passage] of passages) {
            const oldPassage = oldPassages.get(passageId) ?? null;
            if (passage === null || !isSameRange(passage, oldPassage)) {
                continue;
            }
            const movedRanges: StoryWordRange[] = [];
            const spans = oldStoryWords.spans(passage);
            for (const span of spans) {
                let start = span.startCharacterOffsetInCell;
                let end = span.endCharacterOffsetInCell;
                const textChange = textChanges.get(span.cellId);
                if (textChange !== undefined) {
                    const changeStart = textChange.fromCharacter;
                    const changeEnd = changeStart + textChange.textRemoved.length;
                    const charactersOffset = textChange.textWritten.length - textChange.textRemoved.length;
                    if (end > changeStart) {
                        end = Math.max(end, changeEnd) + charactersOffset;
                    }
                    if (start >= changeEnd) {
                        start += charactersOffset;
                    } else if (start > changeStart) {
                        start = changeStart;
                    }
                }
                const movedRange = newStoryWords.rangeBetween(span.cellId, start, end);
                if (movedRange !== null) {
                    movedRanges.push(movedRange);
                }
            }
            const mergedRange = mergeRanges(movedRanges);
            passages.set(passageId, mergedRange);
        }
        const updatedCell = withPassages(cell, passages);
        updatedCells.set(cell.uniqueId, updatedCell);
    }

    const cellsOfUpdatedDocument = newDocument.cells.map((cell) => updatedCells.get(cell.uniqueId) ?? cell);
    const updatedDocument = Document.fromCells(cellsOfUpdatedDocument, newDocument.path, newDocument.suggestions);
    const passagesMovedDiff = AuthorDocDiff.diff(newDocument, updatedDocument);
    return passagesMovedDiff;
}

function passagesOf(cell: Cell | undefined): Map<string, StoryWordRange | null> {
    const passages = new Map<string, StoryWordRange | null>();
    if (cell instanceof SalientConceptCell) {
        for (const reference of cell.references) {
            passages.set(reference.referenceId, reference.storyWordRange);
        }
    }
    if (cell instanceof PlotCell) {
        for (const node of cell.nodes) {
            passages.set(node.nodeId, node.storyWordRange);
        }
    }
    return passages;
}

function withPassages(cell: Cell, passages: Map<string, StoryWordRange | null>): Cell {
    if (cell instanceof SalientConceptCell) {
        const references: SalientConceptReference[] = [];
        for (const [referenceId, passage] of passages) {
            if (passage !== null) {
                const reference = new SalientConceptReference(referenceId, passage);
                references.push(reference);
            }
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
            const passage = passages.get(node.nodeId) ?? null;
            const nodeWithPassage = node.withStoryWordRange(passage);
            return nodeWithPassage;
        });
        const plot = cell.withNodes(nodes);
        return plot;
    }
    return cell;
}

function isSameRange(range: StoryWordRange, otherRange: StoryWordRange | null): boolean {
    if (otherRange === null) {
        return false;
    }
    return range.firstWord === otherRange.firstWord && range.lastWord === otherRange.lastWord;
}

function mergeRanges(ranges: readonly StoryWordRange[]): StoryWordRange | null {
    if (ranges.length === 0) {
        return null;
    }
    const firstWords = ranges.map((range) => range.firstWord);
    const lastWords = ranges.map((range) => range.lastWord);
    const firstWord = Math.min(...firstWords);
    const lastWord = Math.max(...lastWords);
    const mergedRange = new StoryWordRange(firstWord, lastWord);
    return mergedRange;
}
