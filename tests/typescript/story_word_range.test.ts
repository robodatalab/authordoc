import { describe, expect, it } from "vitest";

import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";

describe("story word ranges", () => {
    it.each([
        ["sharing characters", new StoryWordRange("c2", 2, 6), new StoryWordRange("c2", 4, 8), true],
        ["sharing one character", new StoryWordRange("c2", 2, 5), new StoryWordRange("c2", 4, 8), true],
        ["one inside the other", new StoryWordRange("c2", 2, 8), new StoryWordRange("c2", 4, 5), true],
        ["one ending where the other starts", new StoryWordRange("c2", 2, 4), new StoryWordRange("c2", 4, 8), false],
        ["apart", new StoryWordRange("c2", 2, 3), new StoryWordRange("c2", 4, 8), false],
        ["in different cells", new StoryWordRange("c2", 2, 6), new StoryWordRange("c3", 4, 8), false],
    ] as const)("overlap when they share a character of a cell: %s", (_, one, other, expected) => {
        const overlapping = one.overlaps(other);
        const overlappingTheOtherWay = other.overlaps(one);

        expect([overlapping, overlappingTheOtherWay]).toEqual([expected, expected]);
    });
});
