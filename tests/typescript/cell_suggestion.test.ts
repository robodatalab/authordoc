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
import { PlotCell, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { RecapCell } from "../../typescript/storydoc/cells/recap_cell";
import { SalientConceptCell } from "../../typescript/storydoc/cells/salient_concept_cell";
import { TableOfContentsCell } from "../../typescript/storydoc/cells/table_of_contents_cell";
import { TitlePageCell } from "../../typescript/storydoc/cells/title_page_cell";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

describe("a suggestion on a cell", () => {
    it("is off until it is started", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");

        expect(markdown.hasSuggestion()).toBe(false);
    });

    it("is on once started", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");

        markdown.startSuggestion();

        expect(markdown.hasSuggestion()).toBe(true);
    });

    it("keeps the changes once accepted", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");

        markdown.acceptSuggestion();

        expect([markdown.markdownText, markdown.hasSuggestion()]).toEqual(["She saw the open door.", false]);
    });

    it("undoes the changes once rejected", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        markdown.setFolded(true);

        markdown.rejectSuggestion();

        expect([markdown.markdownText, markdown.getFolded(), markdown.hasSuggestion()]).toEqual([
            "She saw the door.",
            false,
            false,
        ]);
    });

    it("goes back to its first start when started twice", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        markdown.startSuggestion();

        markdown.rejectSuggestion();

        expect(markdown.markdownText).toBe("She saw the door.");
    });

    it("changes nothing when rejected without being started", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.setMarkdownText("She saw the open door.");

        markdown.rejectSuggestion();

        expect(markdown.markdownText).toBe("She saw the open door.");
    });

    it("is carried by a clone of the cell", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");

        const clonedMarkdown = markdown.clone();
        clonedMarkdown.rejectSuggestion();

        expect([clonedMarkdown.markdownText, markdown.markdownText, markdown.hasSuggestion()]).toEqual([
            "She saw the door.",
            "She saw the open door.",
            true,
        ]);
    });

    it("is carried by the clone of a document", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const markdown = document.cellWithId("c1") as MarkdownCell;
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");

        const clonedDocument = document.clone();

        const clonedMarkdown = clonedDocument.cellWithId("c1") as MarkdownCell;
        expect([clonedMarkdown.hasSuggestion(), clonedMarkdown.markdownText]).toEqual([
            true,
            "She saw the open door.",
        ]);
    });

    it("undoes a change made to an event of a plot", () => {
        const event = new PlotNode("e1", null, "1.1", "", [], "She sees it.");
        const plot = new PlotCell("The door", [event], [], "She finds the door.", false, "p1");
        plot.startSuggestion();
        const [suggestedEvent] = plot.nodes;
        suggestedEvent.setSummary("She opens it.");

        plot.rejectSuggestion();

        const [eventAfter] = plot.nodes;
        expect(eventAfter.summary).toBe("She sees it.");
    });

    it.each<[string, Cell, (suggestedCell: any) => void]>([
        ["about", new AboutCell(), (about: AboutCell) => about.setAuthorsBio("New text.")],
        ["blurb", new BlurbCell(), (blurb: BlurbCell) => blurb.setBlurbText("New text.")],
        ["chapter", new ChapterCell("Bell"), (chapter: ChapterCell) => chapter.setChapterText("New text.")],
        ["character", new CharacterCell("Varn"), (character: CharacterCell) => character.setBackstory("New text.")],
        ["disclaimer", new DisclaimerCell("Note"), (disclaimer: DisclaimerCell) => disclaimer.setDisclaimerText("New text.")],
        ["divider", new DividerCell(), (divider: DividerCell) => divider.setDividerText("New text.")],
        ["image", new ImageCell("cover.jpg"), (image: ImageCell) => image.setImageText("New text.")],
        ["markdown", new MarkdownCell(), (markdown: MarkdownCell) => markdown.setMarkdownText("New text.")],
        ["note", new NoteCell(), (note: NoteCell) => note.setNoteText("New text.")],
        ["part", new PartCell("Book One"), (part: PartCell) => part.setPartText("New text.")],
        ["place", new PlaceCell("Hollowmere"), (place: PlaceCell) => place.setDescription("New text.")],
        ["plot", new PlotCell("The door"), (plot: PlotCell) => plot.setOverview("New text.")],
        ["recap", new RecapCell("one.author"), (recap: RecapCell) => recap.setRecapText("New text.")],
        ["salient concept", new SalientConceptCell("Bell"), (concept: SalientConceptCell) => concept.setDescription("New text.")],
        ["table of contents", new TableOfContentsCell(), (contents: TableOfContentsCell) => contents.setTableOfContentsText("New text.")],
        ["title page", new TitlePageCell("The Door"), (titlePage: TitlePageCell) => titlePage.setTitlePageText("New text.")],
        ["unknown", new UnknownCell("epigraph"), (unknown: UnknownCell) => unknown.setBodyText("New text.")],
    ])("undoes the changes of every kind of cell once rejected: %s", (_, suggestedCell, change) => {
        const textBefore = suggestedCell.serialize();
        suggestedCell.startSuggestion();
        change(suggestedCell);

        suggestedCell.rejectSuggestion();

        expect([suggestedCell.serialize(), suggestedCell.hasSuggestion()]).toEqual([textBefore, false]);
    });
});
