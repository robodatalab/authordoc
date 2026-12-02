import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { PlotCell, PlotNode } from "../../typescript/storydoc/cells/plot_cell";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";

describe("a plot's characters", () => {
    const THE_STORY = [
        '<!-- cell: character id="v1" title="Captain Varn" -->',
        "",
        '<!-- cell: character id="d1" title="Lia" -->',
        "",
        '<!-- cell: place id="h1" title="Varn\'s house" -->',
        "",
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" characters="d1, h1, x9, v1" -->',
        "",
        '<ol title="How Captain Varn gave her life to buy her daughter time.">',
        "</ol>",
        "",
    ].join("\n");

    it("are the characters the plot follows, in its order, leaving out what is no character", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const characters = plot.characters(document);

        const varn = document.cellWithId("v1");
        const lia = document.cellWithId("d1");
        expect(characters).toEqual([lia, varn]);
    });

    it.each([
        ["its overview is rewritten", (plot: PlotCell) => plot.withOverview("A mother.")],
        ["it is retitled", (plot: PlotCell) => plot.withTitle("A mother")],
        ["its events change", (plot: PlotCell) => plot.withNodes([new PlotNode("e1", null)])],
        ["its concepts change", (plot: PlotCell) => plot.withConcepts([])],
        ["it is folded", (plot: PlotCell) => plot.withFolded(true)],
    ])("are kept when %s", (_, change) => {
        const plot = new PlotCell("The door", [], [], "", false, "p1", [], ["v1", "d1"]);

        const changed = change(plot);

        expect(changed.characterIds).toEqual(["v1", "d1"]);
    });

    it("are written into the plot's marker", () => {
        const varn = new CharacterCell("Captain Varn", "", false, "v1");
        const lia = new CharacterCell("Lia", "", false, "d1");
        const plot = new PlotCell("The door", [], [], "She finds the door.", false, "p1");

        const following = plot.withCharacters([varn, lia]);

        const written = Document.fromCells([following]).text;
        expect(written).toBe(
            [
                '<!-- cell: plot id="p1" title="The door" characters="v1, d1" -->',
                "",
                '<ol title="She finds the door.">',
                "</ol>",
                "",
            ].join("\n"),
        );
    });
});
