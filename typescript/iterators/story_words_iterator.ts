import { MarkdownCell } from "../storydoc/cells/markdown_cell";
import { StoryWordRange } from "../storydoc/cells/story_word_range";
import type { Document } from "../storydoc/storydoc";
import { ProseCellsIterator } from "./prose_cells_iterator";
import { TextWordsIterator } from "./text_words_iterator";

export class StoryWord {
    constructor(
        readonly number: number,
        readonly cellId: string,
        readonly text: string,
        readonly startCharacterOffsetInCell: number,
        readonly endCharacterOffsetInCell: number,
    ) {}
}

export class StoryTextSpan {
    constructor(
        readonly cellId: string,
        readonly startCharacterOffsetInCell: number,
        readonly endCharacterOffsetInCell: number,
    ) {}
}

export class StoryWordsIterator implements Iterable<StoryWord> {
    constructor(private readonly document: Document) {}

    *[Symbol.iterator](): Iterator<StoryWord> {
        let number = 0;
        const proseCells = new ProseCellsIterator(this.document);
        for (const cell of proseCells) {
            const textWords = new TextWordsIterator(cell.markdownText);
            for (const word of textWords) {
                yield new StoryWord(
                    number,
                    cell.uniqueId,
                    word.text,
                    word.startCharacterOffset,
                    word.endCharacterOffset,
                );
                number += 1;
            }
        }
    }

    text(range: StoryWordRange): string {
        const spans = this.spans(range);
        const cellTexts = spans.map((span) => {
            const cell = this.document.cellWithId(span.cellId);
            if (!(cell instanceof MarkdownCell)) {
                return "";
            }
            const cellText = cell.markdownText.slice(
                span.startCharacterOffsetInCell,
                span.endCharacterOffsetInCell,
            );
            return cellText;
        });
        return cellTexts.join("\n\n");
    }

    spans(range: StoryWordRange): StoryTextSpan[] {
        const proseCells = new ProseCellsIterator(this.document);
        const proseCellIds = Array.from(proseCells, (cell) => cell.uniqueId);
        if (!proseCellIds.includes(range.cellId)) {
            return [];
        }
        const span = new StoryTextSpan(range.cellId, range.start, range.end);
        return [span];
    }

    rangeBetween(
        cellId: string,
        startCharacterOffsetInCell: number,
        endCharacterOffsetInCell: number,
    ): StoryWordRange | null {
        const overlappingWords = Array.from(this).filter(
            (word) =>
                word.cellId === cellId &&
                word.startCharacterOffsetInCell < endCharacterOffsetInCell &&
                startCharacterOffsetInCell < word.endCharacterOffsetInCell,
        );
        if (overlappingWords.length === 0) {
            return null;
        }
        const firstWord = overlappingWords[0];
        const lastWord = overlappingWords[overlappingWords.length - 1];
        const storyWordRange = new StoryWordRange(
            cellId,
            firstWord.startCharacterOffsetInCell,
            lastWord.endCharacterOffsetInCell,
        );
        return storyWordRange;
    }
}
