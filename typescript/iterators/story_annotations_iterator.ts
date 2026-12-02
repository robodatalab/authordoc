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
            if (cell.kind !== this.cellKind) {
                continue;
            }
            if (
                !(
                    cell instanceof SalientConceptCell ||
                    cell instanceof PlotCell
                )
            ) {
                continue;
            }
            const annotated = cell.annotatedPassages;
            const passages = annotated.passages.map((passage) => {
                const range = passage.storyWordRange;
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
                    passage.passageId,
                    range.cellId,
                    range.start,
                    range.end,
                    wordsItCovers,
                );
            });
            yield new StoryAnnotationInTheStory(
                cell.uniqueId,
                annotated.title,
                annotated.description,
                passages,
            );
        }
    }
}
