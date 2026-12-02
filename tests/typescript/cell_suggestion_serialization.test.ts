import { describe, expect, it } from "vitest";

import { AuthorDocDiff } from "../../typescript/diff";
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
import { PlotCell } from "../../typescript/storydoc/cells/plot_cell";
import { RecapCell } from "../../typescript/storydoc/cells/recap_cell";
import { SalientConceptCell } from "../../typescript/storydoc/cells/salient_concept_cell";
import { TableOfContentsCell } from "../../typescript/storydoc/cells/table_of_contents_cell";
import { TitlePageCell } from "../../typescript/storydoc/cells/title_page_cell";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import { Document } from "../../typescript/storydoc/storydoc";

describe("the suggestion of a serialized cell", () => {
    it("is written into the marker of the cell as the cell it started from", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");

        const text = markdown.serialize();

        expect(text).toBe(
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n' +
                "\n" +
                "She saw the open door.",
        );
    });

    it("is not written once accepted", () => {
        const markdown = new MarkdownCell("She saw the door.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        markdown.acceptSuggestion();

        const text = markdown.serialize();

        expect(text).toBe('<!-- cell: markdown id="c1" -->\n\nShe saw the open door.');
    });

    it("is on again once the cell is read back", () => {
        const text =
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n' +
            "\n" +
            "She saw the open door.";

        const markdown = MarkdownCell.deserialize(text);

        expect([markdown.hasSuggestion(), markdown.markdownText]).toEqual([true, "She saw the open door."]);
    });

    it("undoes the changes of a cell read back once rejected", () => {
        const text =
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n' +
            "\n" +
            "She saw the open door.";
        const markdown = MarkdownCell.deserialize(text);

        markdown.rejectSuggestion();

        expect([markdown.markdownText, markdown.hasSuggestion()]).toEqual(["She saw the door.", false]);
    });

    it("is written back as it was read", () => {
        const text =
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nShe saw the door." -->\n' +
            "\n" +
            "She saw the open door.";
        const markdown = MarkdownCell.deserialize(text);

        const writtenText = markdown.serialize();

        expect(writtenText).toBe(text);
    });

    it("is written on one line when the cell holds a line separator", () => {
        const markdown = new MarkdownCell("One.\u2028Two.", false, "c1");
        markdown.startSuggestion();

        const text = markdown.serialize();

        expect(text).toBe(
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nOne.\\u2028Two." -->\n' +
                "\n" +
                "One.\u2028Two.",
        );
    });

    it("gives back a line separator once read back and rejected", () => {
        const text =
            '<!-- cell: markdown id="c1" suggestion="<!-- cell: markdown id=\\"c1\\" --\\>\\n\\nOne.\\u2028Two." -->\n' +
            "\n" +
            "Three.";
        const markdown = MarkdownCell.deserialize(text);

        markdown.rejectSuggestion();

        expect(markdown.markdownText).toBe("One.\u2028Two.");
    });

    it("gives back a backslash before a u as it was", () => {
        const markdown = new MarkdownCell("One.\\u2028Two.", false, "c1");
        markdown.startSuggestion();
        markdown.setMarkdownText("Three.");
        const text = markdown.serialize();
        const readMarkdown = MarkdownCell.deserialize(text);

        readMarkdown.rejectSuggestion();

        expect(readMarkdown.markdownText).toBe("One.\\u2028Two.");
    });

    it("is not among the attributes of a cell of an unknown kind", () => {
        const text =
            '<!-- cell: epigraph id="c1" attribution="Anon" suggestion="<!-- cell: epigraph id=\\"c1\\" --\\>" -->\n' +
            "\n" +
            "A line of verse.";

        const unknown = UnknownCell.deserialize(text);

        expect(unknown.attrs).toEqual({ attribution: "Anon" });
    });

    it("stays on in a document that is written and read back", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const markdown = document.cellWithId("c1") as MarkdownCell;
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        const documentText = document.serialize();

        const readDocument = Document.deserialize(documentText);

        const readMarkdown = readDocument.cellWithId("c1") as MarkdownCell;
        readMarkdown.rejectSuggestion();
        expect(readDocument.serialize()).toBe('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
    });

    it("is given to a document by the difference from it to a document that has one", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const newDocument = document.clone();
        const markdown = newDocument.cellWithId("c1") as MarkdownCell;
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        const documentDiff = AuthorDocDiff.diff(document, newDocument);

        const changedDocument = documentDiff.apply(document);

        const changedMarkdown = changedDocument.cellWithId("c1") as MarkdownCell;
        expect([changedMarkdown.hasSuggestion(), changedMarkdown.markdownText]).toEqual([
            true,
            "She saw the open door.",
        ]);
    });

    it("is taken off a document by the inverted difference", () => {
        const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
        const newDocument = document.clone();
        const markdown = newDocument.cellWithId("c1") as MarkdownCell;
        markdown.startSuggestion();
        markdown.setMarkdownText("She saw the open door.");
        const documentDiff = AuthorDocDiff.diff(document, newDocument);
        const invertedDiff = documentDiff.invert();

        const restoredDocument = invertedDiff.apply(newDocument);

        expect(restoredDocument.serialize()).toBe('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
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
    ])("undoes the changes of every kind of cell read back once rejected: %s", (_, suggestedCell, change) => {
        const textBefore = suggestedCell.serialize();
        suggestedCell.startSuggestion();
        change(suggestedCell);
        const suggestedText = suggestedCell.serialize();
        const readDocument = Document.deserialize(suggestedText);
        const [readCell] = readDocument.cells;

        readCell.rejectSuggestion();

        expect([readCell.serialize(), readCell.hasSuggestion()]).toEqual([textBefore, false]);
    });
});
