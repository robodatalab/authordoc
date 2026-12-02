import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import {
    PlotCell,
    PlotEdge,
    PlotNode,
} from "../../typescript/storydoc/cells/plot_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { PlaceCell } from "../../typescript/storydoc/cells/place_cell";

const THE_PLOT = new PlotCell(
    "The bell",
    [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))],
    [],
    "",
    false,
    "p1",
);

describe("a plot's events", () => {
    const THE_PLOT = [
        '<!-- cell: plot id="p2" title="Captain Varn and her daughter" edges="x1:e1>e2" -->',
        "",
        '<ol title="How Captain Varn gave her life to buy her daughter time.">',
        '<li id="e1" timestamp="1.1" place="h1" characters="v1, d1" words="m1:412-468">Captain Varn watches the news with her daughter.</li>',
        '<li id="e2" timestamp="1.4" place="c1" characters="v1">Varn is given command of the corvette.</li>',
        "</ol>",
        "",
    ].join("\n");

    it("are read with their timestamp, place, characters, words and summary", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells;

        expect(plot).toMatchObject({
            title: "Captain Varn and her daughter",
            overview: "How Captain Varn gave her life to buy her daughter time.",
            nodes: [
                new PlotNode(
                    "e1",
                    new StoryWordRange("m1", 412, 468),
                    "1.1",
                    "h1",
                    ["v1", "d1"],
                    "Captain Varn watches the news with her daughter.",
                ),
                new PlotNode(
                    "e2",
                    null,
                    "1.4",
                    "c1",
                    ["v1"],
                    "Varn is given command of the corvette.",
                ),
            ],
            edges: [new PlotEdge("x1", "e1", "e2")],
        });
    });

    it("are written in the order the plot gives them, the words only of an event the story tells", () => {
        const plot = new PlotCell(
            "The door",
            [
                new PlotNode("e2", null, "1.2", "h2", [], "She opens the door."),
                new PlotNode("e1", new StoryWordRange("m1", 8, 17), "1.1", "h2", ["v1"], "She finds the door."),
            ],
            [new PlotEdge("x1", "e1", "e2")],
            "She finds a door, and opens it.",
            false,
            "p1",
        );

        const written = Document.fromCells([plot]).text;

        expect(written).toBe(
            [
                '<!-- cell: plot id="p1" title="The door" edges="x1:e1>e2" -->',
                "",
                '<ol title="She finds a door, and opens it.">',
                '<li id="e2" timestamp="1.2" place="h2">She opens the door.</li>',
                '<li id="e1" timestamp="1.1" place="h2" characters="v1" words="m1:8-17">She finds the door.</li>',
                "</ol>",
                "",
            ].join("\n"),
        );
    });

    it("are none in a body that is not a list of them, which is all overview", () => {
        const [plot] = Document.deserialize(
            '<!-- cell: plot id="p1" title="The door" -->\n\nShe finds the door.\n',
        ).cells;

        expect(plot).toMatchObject({
            overview: "She finds the door.",
            nodes: [],
        });
    });

    it("are kept when the overview is rewritten", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];

        const redescribed = plot.withOverview("How a mother bought her daughter time.");

        expect(redescribed.overview).toBe("How a mother bought her daughter time.");
        expect(redescribed.nodes).toEqual(plot.nodes);
    });

    it("are read again from the body when the body is rewritten", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];

        const rewritten = plot.withSource(
            '<ol title="A mother.">\n<li id="e1" timestamp="2.1" place="o1">Varn calls her daughter.</li>\n</ol>',
        );

        expect(rewritten).toMatchObject({
            overview: "A mother.",
            nodes: [new PlotNode("e1", null, "2.1", "o1", [], "Varn calls her daughter.")],
            edges: plot.edges,
        });
    });

    it("are found by their id", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];

        const found = plot.getNodeById("e2");

        expect(found).toBe(plot.nodes[1]);
    });

    it("are not found by an id no event has", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];

        expect(() => plot.getNodeById("e3")).toThrow();
    });

    it("take a new moment, place, characters, summary and words, one at a time", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];
        const [event] = plot.nodes;

        const timed = event.withTimestamp("2.1");
        const moved = timed.withPlace(new PlaceCell("Orbit", "", false, "o1"));
        const recast = moved.withCharacters([new CharacterCell("Lia", "", false, "d1")]);
        const retold = recast.withSummary("Varn calls her daughter.");
        const untold = retold.withStoryWordRange(null);

        expect(untold).toEqual(new PlotNode("e1", null, "2.1", "o1", ["d1"], "Varn calls her daughter."));
        expect(event.summary).toBe("Captain Varn watches the news with her daughter.");
    });

    it("happen in no place once given none", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];
        const [event] = plot.nodes;

        const nowhere = event.withPlace(null);

        expect(nowhere.placeId).toBe("");
    });

    it.each([
        ["the place of its id", "h1", new PlaceCell("Varn's house", "", false, "h1")],
        ["none when no cell has its id", "h9", undefined],
        ["none when the cell of its id is not a place", "v1", undefined],
    ] as const)("find in the document %s", (_, placeId, expected) => {
        const document = Document.fromCells([
            new PlaceCell("Varn's house", "", false, "h1"),
            new CharacterCell("Captain Varn", "", false, "v1"),
        ]);
        const event = new PlotNode("e1", null, "1.1", placeId, [], "");

        const place = event.place(document);

        expect(place).toEqual(expected);
    });

    it.each([
        [
            "the characters of their ids, in the event's order",
            ["d1", "v1"],
            [
                new CharacterCell("Lia", "", false, "d1"),
                new CharacterCell("Captain Varn", "", false, "v1"),
            ],
        ],
        ["no character when no cell has its id", ["v9"], []],
        ["no character when the cell of its id is not a character", ["h1"], []],
        ["no characters when the event references none", [], []],
    ] as const)("find in the document %s", (_, characterIds, expected) => {
        const document = Document.fromCells([
            new PlaceCell("Varn's house", "", false, "h1"),
            new CharacterCell("Captain Varn", "", false, "v1"),
            new CharacterCell("Lia", "", false, "d1"),
        ]);
        const event = new PlotNode("e1", null, "1.1", "", characterIds, "");

        const characters = event.characters(document);

        expect(characters).toEqual(expected);
    });

    it("one is put in place of the event of its id", () => {
        const [plot] = Document.deserialize(THE_PLOT).cells as PlotCell[];
        const [first, second] = plot.nodes;
        const retold = second.withSummary("Varn takes command of the corvette.");

        const replotted = plot.withNode(retold);

        expect(replotted.nodes).toEqual([first, retold]);
        expect(replotted.edges).toEqual(plot.edges);
        expect(plot.nodes).toEqual([first, second]);
    });
});
