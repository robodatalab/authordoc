import { deserializeKind } from "../storydoc/parser";
import { PlotCell } from "../storydoc/cells/plot_cell";
import { SalientConceptCell } from "../storydoc/cells/salient_concept_cell";
import { StoryWordRange } from "../storydoc/cells/story_word_range";
import type { Document } from "../storydoc/storydoc";
import { StoryWordsIterator } from "./story_words_iterator";

export class StoryWordRangeInTheStory extends StoryWordRange {
    constructor(
        readonly passageId: string,
        cellId: string,
        start: number,
        end: number,
        readonly wordsItCovers: string,
    ) {
        super(cellId, start, end);
    }
}

export class StoryAnnotationInTheStory {
    constructor(
        readonly annotationCellId: string,
        readonly title: string,
        readonly description: string,
        readonly passages: readonly StoryWordRangeInTheStory[],
    ) {}
}

export class StoryAnnotationsIterator implements Iterable<StoryAnnotationInTheStory> {
    constructor(
        private readonly document: Document,
        private readonly cellKind: string,
    ) {}

    *[Symbol.iterator](): Iterator<StoryAnnotationInTheStory> {
        const storyWordsIterator = new StoryWordsIterator(this.document);
        const storyWords = Array.from(storyWordsIterator);
        for (const cell of this.document.cells) {
            const cellText = cell.serialize();
            const kind = deserializeKind(cellText);
            if (kind !== this.cellKind) {
                continue;
            }
            const passageRanges: [string, StoryWordRange][] = [];
            let description: string;
            if (cell instanceof SalientConceptCell) {
                description = cell.source;
                for (const reference of cell.references) {
                    passageRanges.push([
                        reference.referenceId,
                        reference.storyWordRange,
                    ]);
                }
            } else if (cell instanceof PlotCell) {
                description = cell.overview;
                for (const node of cell.nodes) {
                    if (node.storyWordRange !== null) {
                        passageRanges.push([node.nodeId, node.storyWordRange]);
                    }
                }
            } else {
                continue;
            }
            const passages = passageRanges.map(([passageId, range]) => {
                const wordsCovered = storyWords
                    .filter(
                        (word) =>
                            word.cellId === range.cellId &&
                            word.startCharacterOffsetInCell < range.end &&
                            range.start < word.endCharacterOffsetInCell,
                    )
                    .map((word) => word.text);
                const wordsItCovers = wordsCovered.join(" ");
                return new StoryWordRangeInTheStory(
                    passageId,
                    range.cellId,
                    range.start,
                    range.end,
                    wordsItCovers,
                );
            });
            const annotation = new StoryAnnotationInTheStory(
                cell.uniqueId,
                cell.title,
                description,
                passages,
            );
            yield annotation;
        }
    }
}
