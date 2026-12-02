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
import { RecapCell } from "../../typescript/storydoc/cells/recap_cell";
import { SalientConceptCell } from "../../typescript/storydoc/cells/salient_concept_cell";
import { TableOfContentsCell } from "../../typescript/storydoc/cells/table_of_contents_cell";
import { TitlePageCell } from "../../typescript/storydoc/cells/title_page_cell";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import { deserializeSource } from "../../typescript/storydoc/parser";

interface CellWithText {
    namedCell: Cell;
    getText: () => string;
    setText: (text: string) => void;
}

const EVERY_KIND_OF_CELL_WITH_TEXT: [string, () => CellWithText][] = [
    [
        "about",
        () => {
            const namedCell = new AboutCell("", "", "", "", "Old text.", false, "a1");
            const getText = () => namedCell.authorsBio;
            const setText = (text: string) => namedCell.setAuthorsBio(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "blurb",
        () => {
            const namedCell = new BlurbCell("Old text.", false, "b1");
            const getText = () => namedCell.blurbText;
            const setText = (text: string) => namedCell.setBlurbText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "chapter",
        () => {
            const namedCell = new ChapterCell("Bell", "Old text.", false, "h1");
            const getText = () => namedCell.chapterText;
            const setText = (text: string) => namedCell.setChapterText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "character",
        () => {
            const namedCell = new CharacterCell("Captain Varn", "Old text.", false, "v1");
            const getText = () => namedCell.backstory;
            const setText = (text: string) => namedCell.setBackstory(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "disclaimer",
        () => {
            const namedCell = new DisclaimerCell("Disclaimer", "Old text.", false, "d1");
            const getText = () => namedCell.disclaimerText;
            const setText = (text: string) => namedCell.setDisclaimerText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "divider",
        () => {
            const namedCell = new DividerCell("Old text.", false, "x1");
            const getText = () => namedCell.dividerText;
            const setText = (text: string) => namedCell.setDividerText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "image",
        () => {
            const namedCell = new ImageCell("art/cover.jpg", true, "Old text.", false, "i1");
            const getText = () => namedCell.imageText;
            const setText = (text: string) => namedCell.setImageText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "markdown",
        () => {
            const namedCell = new MarkdownCell("Old text.", false, "c1");
            const getText = () => namedCell.markdownText;
            const setText = (text: string) => namedCell.setMarkdownText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "note",
        () => {
            const namedCell = new NoteCell("Old text.", false, "n1");
            const getText = () => namedCell.noteText;
            const setText = (text: string) => namedCell.setNoteText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "part",
        () => {
            const namedCell = new PartCell("Book One", "Old text.", false, "p1");
            const getText = () => namedCell.partText;
            const setText = (text: string) => namedCell.setPartText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "place",
        () => {
            const namedCell = new PlaceCell("Hollowmere village", "Old text.", false, "hv");
            const getText = () => namedCell.description;
            const setText = (text: string) => namedCell.setDescription(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "recap",
        () => {
            const namedCell = new RecapCell("one.author", "Old text.", false, "r1");
            const getText = () => namedCell.recapText;
            const setText = (text: string) => namedCell.setRecapText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "salient concept",
        () => {
            const namedCell = new SalientConceptCell("Bell", [], "Old text.", false, "k1");
            const getText = () => namedCell.description;
            const setText = (text: string) => namedCell.setDescription(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "table of contents",
        () => {
            const namedCell = new TableOfContentsCell("Old text.", false, "t1");
            const getText = () => namedCell.tableOfContentsText;
            const setText = (text: string) => namedCell.setTableOfContentsText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "title page",
        () => {
            const namedCell = new TitlePageCell("The Door", "", "", "", "", "", "", "", "", "Old text.", false, "tp1");
            const getText = () => namedCell.titlePageText;
            const setText = (text: string) => namedCell.setTitlePageText(text);
            return { namedCell, getText, setText };
        },
    ],
    [
        "unknown",
        () => {
            const namedCell = new UnknownCell("epigraph", {}, "Old text.", false, "u1");
            const getText = () => namedCell.bodyText;
            const setText = (text: string) => namedCell.setBodyText(text);
            return { namedCell, getText, setText };
        },
    ],
];

describe("the text under the marker of a cell", () => {
    it.each(EVERY_KIND_OF_CELL_WITH_TEXT)("is read by its name: %s", (_, newCell) => {
        const { getText } = newCell();

        const text = getText();

        expect(text).toBe("Old text.");
    });

    it.each(EVERY_KIND_OF_CELL_WITH_TEXT)("is written under the marker once set by its name: %s", (_, newCell) => {
        const { namedCell, getText, setText } = newCell();

        setText("New text.");

        const text = getText();
        const cellText = namedCell.serialize();
        const textUnderMarker = deserializeSource(cellText);
        expect([text, textUnderMarker]).toEqual(["New text.", "New text."]);
    });
});
