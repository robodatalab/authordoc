import type { StoryWordRange } from "./story_word_range";

export class AnnotatedPassage {
    constructor(
        readonly passageId: string,
        readonly storyWordRange: StoryWordRange,
    ) {}
}

export class AnnotatedPassages {
    constructor(
        readonly title: string,
        readonly description: string,
        readonly passages: readonly AnnotatedPassage[],
    ) {}
}
