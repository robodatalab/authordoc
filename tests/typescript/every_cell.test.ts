import { describe, expect, it } from "vitest";

import type { Cell } from "../../typescript/storydoc/cell";
import { AboutCell } from "../../typescript/storydoc/cells/about_cell";
import { BlurbCell } from "../../typescript/storydoc/cells/blurb_cell";
import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { DisclaimerCell } from "../../typescript/storydoc/cells/disclaimer_cell";
import { DividerCell } from "../../typescript/storydoc/cells/divider_cell";
import { ImageCell } from "../../typescript/storydoc/cells/image_cell";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import { NoteCell } from "../../typescript/storydoc/cells/note_cell";
import { PartCell } from "../../typescript/storydoc/cells/part_cell";
import { PlaceCell } from "../../typescript/storydoc/cells/place_cell";
import { PlotCell, PlotEdge, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { RecapCell } from "../../typescript/storydoc/cells/recap_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { TableOfContentsCell } from "../../typescript/storydoc/cells/table_of_contents_cell";
import { TitlePageCell } from "../../typescript/storydoc/cells/title_page_cell";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

const EVERY_KIND_OF_CELL: [string, () => Cell][] = [
    ["about", () => new AboutCell("kdp.example", "site.example", "sub.example", "me.jpg", "About me.", false, "a1")],
    ["blurb", () => new BlurbCell("A door opens.", false, "b1")],
    ["chapter", () => new ChapterCell("Bell", "The bell rings.", false, "h1")],
    ["character", () => new CharacterCell("Captain Varn", "She left the fleet.", false, "v1", ["k1"])],
    ["disclaimer", () => new DisclaimerCell("Disclaimer", "All invented.", false, "d1")],
    ["divider", () => new DividerCell("", false, "x1")],
    ["image", () => new ImageCell("art/cover.jpg", false, "The cover.", false, "i1")],
    ["markdown", () => new MarkdownCell("She saw the door.", false, "c1")],
    ["note", () => new NoteCell("Check the dates.", false, "n1")],
    ["part", () => new PartCell("Book One", "", false, "p1")],
    ["place", () => new PlaceCell("Hollowmere village", "A village of weavers.", false, "hv", "en")],
    [
        "plot",
        () =>
            new PlotCell(
                "The door",
                [new PlotNode("e1", new StoryWordRange("c1", 0, 17), "1.1", "hv", ["v1"], "She sees it.")],
                [new PlotEdge("x1", "e1", "e1")],
                "She finds the door.",
                false,
                "pl1",
                ["k1"],
                ["v1"],
            ),
    ],
    ["recap", () => new RecapCell("one.author", "Before this.", false, "r1")],
    [
        "salient concept",
        () =>
            new SalientConceptCell(
                "Bell",
                [new SalientConceptReference("r1", new StoryWordRange("c1", 8, 17))],
                "What she saw.",
                false,
                "k1",
            ),
    ],
    ["table of contents", () => new TableOfContentsCell("", false, "t1")],
    [
        "title page",
        () =>
            new TitlePageCell(
                "The Door",
                "A story",
                "A. Writer",
                "Press",
                "2026",
                "1",
                "123",
                "B. Painter",
                "en",
                "",
                false,
                "tp1",
            ),
    ],
    ["unknown", () => new UnknownCell("epigraph", { by: "Anon" }, "A line.", false, "u1")],
];

describe("every kind of cell", () => {
    it.each(EVERY_KIND_OF_CELL)("clones to another cell written as it is: %s", (_, newCell) => {
        const originalCell = newCell();

        const clonedCell = originalCell.clone();

        expect(clonedCell).not.toBe(originalCell);
        expect([clonedCell.constructor, clonedCell.serialize()]).toEqual([
            originalCell.constructor,
            originalCell.serialize(),
        ]);
    });

    it.each(EVERY_KIND_OF_CELL)("is folded once set folded: %s", (_, newCell) => {
        const foldedCell = newCell();

        foldedCell.setFolded(true);

        const cellText = foldedCell.serialize();
        expect([foldedCell.getFolded(), cellText.includes('folded="true"')]).toEqual([true, true]);
    });

    it.each(EVERY_KIND_OF_CELL)("leaves its clone unfolded when folded: %s", (_, newCell) => {
        const foldedCell = newCell();
        const clonedCell = foldedCell.clone();

        foldedCell.setFolded(true);

        expect(clonedCell.getFolded()).toBe(false);
    });

    it.each(EVERY_KIND_OF_CELL)("is read by a document as its own kind of cell: %s", (_, newCell) => {
        const writtenCell = newCell();
        const text = writtenCell.serialize();

        const document = Document.deserialize(text);

        const [readCell] = document.cells;
        expect([readCell.constructor, readCell.serialize()]).toEqual([writtenCell.constructor, text]);
    });

    it.each<[string, { deserialize(text: string): Cell }, string]>([
        ["about", AboutCell, '<!-- cell: markdown id="c1" -->'],
        ["blurb", BlurbCell, '<!-- cell: markdown id="c1" -->'],
        ["chapter", ChapterCell, '<!-- cell: markdown id="c1" -->'],
        ["character", CharacterCell, '<!-- cell: markdown id="c1" -->'],
        ["disclaimer", DisclaimerCell, '<!-- cell: markdown id="c1" -->'],
        ["divider", DividerCell, '<!-- cell: markdown id="c1" -->'],
        ["image", ImageCell, '<!-- cell: markdown id="c1" -->'],
        ["markdown", MarkdownCell, '<!-- cell: note id="c1" -->'],
        ["note", NoteCell, '<!-- cell: markdown id="c1" -->'],
        ["part", PartCell, '<!-- cell: markdown id="c1" -->'],
        ["place", PlaceCell, '<!-- cell: markdown id="c1" -->'],
        ["plot", PlotCell, '<!-- cell: markdown id="c1" -->'],
        ["recap", RecapCell, '<!-- cell: markdown id="c1" -->'],
        ["salient concept", SalientConceptCell, '<!-- cell: markdown id="c1" -->'],
        ["table of contents", TableOfContentsCell, '<!-- cell: markdown id="c1" -->'],
        ["title page", TitlePageCell, '<!-- cell: markdown id="c1" -->'],
        ["unknown", UnknownCell, '<!-- cell: markdown id="c1" -->'],
    ])("is not read from the text of another kind of cell: %s", (_, cellType, text) => {
        expect(() => cellType.deserialize(text)).toThrow();
    });
});
