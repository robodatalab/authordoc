import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { MarkdownCell } from "../../typescript/storydoc/cells/markdown_cell";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import {
    PlotCell,
    PlotEdge,
    PlotNode,
} from "../../typescript/storydoc/cells/plot_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";
import { UnknownCell } from "../../typescript/storydoc/cells/unknown_cell";
import type { Cell } from "../../typescript/storydoc/cell";
import { ChapterCell } from "../../typescript/storydoc/cells/chapter_cell";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { PlaceCell } from "../../typescript/storydoc/cells/place_cell";
import {
    moveTheSectionDown,
    moveTheSectionUp,
    removeTheSection,
    standsOutsideTheStory,
} from "../../typescript/story_sections";
import {
    StoryTextSpan,
    StoryWord,
    StoryWordsIterator,
} from "../../typescript/iterators/story_words_iterator";
import { BreadthFirstPlacesIterator } from "../../typescript/iterators/breadth_first_places_iterator";
import { DepthFirstPlacesIterator } from "../../typescript/iterators/depth_first_places_iterator";
import {
    PlotsIterator,
    getPlotOfEdge,
    getPlotOfNode,
} from "../../typescript/iterators/plots_iterator";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";
import { TopLevelPlacesIterator } from "../../typescript/iterators/top_level_places_iterator";
import { AuthorDocDiff } from "../../typescript/diff";
import { parse, parseSuggestions } from "../../typescript/parser";
import { withSynchronizedPassages } from "../../typescript/passages_synchronizer";

interface CorpusCase {
    name: string;
    text: string;
    cells: { kind: string; source: string; id: string }[];
    suggestions: { id: string; changes: string[] }[];
    dumped: string;
}

const CORPUS: { cases: CorpusCase[] } = JSON.parse(
    readFileSync(join(__dirname, "../storydoc_corpus.json"), "utf-8"),
);

describe("the shared corpus — the same documents authordoc/parser.py reads", () => {
    it.each(CORPUS.cases)("reads $name", ({ text, cells }) => {
        const parsed = parse(text).map((cell) => ({
            kind: cell.kind,
            source: cell.source,
            id: cell.uniqueId,
        }));

        expect(parsed).toEqual(cells);
    });

    it.each(CORPUS.cases)("reads the suggestions of $name", ({ text, suggestions }) => {
        const parsed = parseSuggestions(text).map((suggestion) => ({
            id: suggestion.cellId,
            changes: AuthorDocDiff.fromSuggestion(suggestion).changes.map((change) => change.constructor.name),
        }));

        expect(parsed).toEqual(suggestions);
    });

    it.each(CORPUS.cases)(
        "writes back byte for byte: $name",
        ({ text, dumped }) => {
            const document = new Document(text);

            const written = document.serialize();

            expect(written).toBe(dumped);
        },
    );

    it.each(CORPUS.cases)("survives a round trip: $name", ({ text }) => {
        const document = new Document(text);
        const written = document.serialize();

        const readBack = new Document(written);
        const writtenAgain = readBack.serialize();

        expect(writtenAgain).toBe(written);
    });
});

describe("a salient concept's references", () => {
    it("are read with their ids", () => {
        const document = new Document(
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
        );

        const [salientConcept] = document.cells;

        expect(salientConcept).toMatchObject({
            references: [
                new SalientConceptReference("r1", new StoryWordRange("m1", 8, 17)),
                new SalientConceptReference("r2", new StoryWordRange("m1", 0, 7)),
            ],
        });
    });

    it("are given an id when written without one", () => {
        vi.spyOn(crypto, "randomUUID").mockReturnValueOnce(
            "3f1c0e2a-0000-4000-8000-000000000001",
        );
        const document = new Document(
            '<!-- cell: salient-concept id="k1" title="Door" words="m1:8-17" -->\n',
        );

        const [salientConcept] = document.cells;

        expect(salientConcept).toMatchObject({
            references: [
                new SalientConceptReference(
                    "3f1c0e2a-0000-4000-8000-000000000001",
                    new StoryWordRange("m1", 8, 17),
                ),
            ],
        });
    });

    it("are written with their ids", () => {
        const salientConcept = new SalientConceptCell(
            "Door",
            [
                new SalientConceptReference("r1", new StoryWordRange("m1", 8, 17)),
                new SalientConceptReference("r2", new StoryWordRange("m1", 0, 7)),
            ],
            "",
            false,
            null,
            "k1",
        );

        const written = Document.fromCells([salientConcept]).text;

        expect(written).toBe(
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
        );
    });
});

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
        const [plot] = new Document(THE_PLOT).cells;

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
            null,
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
        const [plot] = new Document(
            '<!-- cell: plot id="p1" title="The door" -->\n\nShe finds the door.\n',
        ).cells;

        expect(plot).toMatchObject({
            overview: "She finds the door.",
            nodes: [],
        });
    });

    it("are kept when the overview is rewritten", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];

        const redescribed = plot.withOverview("How a mother bought her daughter time.");

        expect(redescribed.overview).toBe("How a mother bought her daughter time.");
        expect(redescribed.nodes).toEqual(plot.nodes);
    });

    it("are read again from the body when the body is rewritten", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];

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
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];

        const found = plot.getNodeById("e2");

        expect(found).toBe(plot.nodes[1]);
    });

    it("are not found by an id no event has", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];

        expect(() => plot.getNodeById("e3")).toThrow();
    });

    it("take a new moment, place, characters, summary and words, one at a time", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];
        const [event] = plot.nodes;

        const timed = event.withTimestamp("2.1");
        const moved = timed.withPlace(new PlaceCell("Orbit", "", false, null, "o1"));
        const recast = moved.withCharacters([new CharacterCell("Lia", "", false, null, "d1")]);
        const retold = recast.withSummary("Varn calls her daughter.");
        const untold = retold.withStoryWordRange(null);

        expect(untold).toEqual(new PlotNode("e1", null, "2.1", "o1", ["d1"], "Varn calls her daughter."));
        expect(event.summary).toBe("Captain Varn watches the news with her daughter.");
    });

    it("happen in no place once given none", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];
        const [event] = plot.nodes;

        const nowhere = event.withPlace(null);

        expect(nowhere.placeId).toBe("");
    });

    it.each([
        ["the place of its id", "h1", new PlaceCell("Varn's house", "", false, null, "h1")],
        ["none when no cell has its id", "h9", undefined],
        ["none when the cell of its id is not a place", "v1", undefined],
    ] as const)("find in the document %s", (_, placeId, expected) => {
        const document = Document.fromCells([
            new PlaceCell("Varn's house", "", false, null, "h1"),
            new CharacterCell("Captain Varn", "", false, null, "v1"),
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
                new CharacterCell("Lia", "", false, null, "d1"),
                new CharacterCell("Captain Varn", "", false, null, "v1"),
            ],
        ],
        ["no character when no cell has its id", ["v9"], []],
        ["no character when the cell of its id is not a character", ["h1"], []],
        ["no characters when the event references none", [], []],
    ] as const)("find in the document %s", (_, characterIds, expected) => {
        const document = Document.fromCells([
            new PlaceCell("Varn's house", "", false, null, "h1"),
            new CharacterCell("Captain Varn", "", false, null, "v1"),
            new CharacterCell("Lia", "", false, null, "d1"),
        ]);
        const event = new PlotNode("e1", null, "1.1", "", characterIds, "");

        const characters = event.characters(document);

        expect(characters).toEqual(expected);
    });

    it("one is put in place of the event of its id", () => {
        const [plot] = new Document(THE_PLOT).cells as PlotCell[];
        const [first, second] = plot.nodes;
        const retold = second.withSummary("Varn takes command of the corvette.");

        const replotted = plot.withNode(retold);

        expect(replotted.nodes).toEqual([first, retold]);
        expect(replotted.edges).toEqual(plot.edges);
        expect(plot.nodes).toEqual([first, second]);
    });
});

describe("a plot's edges", () => {
    it("belong to the plot that has them", () => {
        const theDoor = new PlotCell(
            "The door",
            [new PlotNode("e1", null), new PlotNode("e2", null)],
            [new PlotEdge("x1", "e1", "e2")],
            "",
            false,
            null,
            "p1",
        );
        const theBell = new PlotCell(
            "The bell",
            [new PlotNode("e3", null), new PlotNode("e4", null)],
            [new PlotEdge("x2", "e3", "e4")],
            "",
            false,
            null,
            "p2",
        );
        const document = Document.fromCells([theDoor, theBell]);

        const plot = getPlotOfEdge(document, new PlotEdge("x2", "e3", "e4"));

        expect(plot.title).toBe("The bell");
    });
});

describe("the plot of an event", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new PlotCell(
                "The door",
                [new PlotNode("e1", null), new PlotNode("e2", null)],
                [new PlotEdge("x1", "e1", "e2")],
                "",
                false,
                null,
                "p1",
            ),
            new PlotCell(
                "The bell",
                [new PlotNode("e3", null), new PlotNode("e4", null)],
                [new PlotEdge("x2", "e3", "e4")],
                "",
                false,
                null,
                "p2",
            ),
        ]);

    it.each([
        ["in the first plot", new PlotNode("e1", null), "The door"],
        ["in the second plot", new PlotNode("e4", null), "The bell"],
    ] as const)("belong to the plot that has them: %s", (_, node, expectedTitle) => {
        const document = writtenDocument();

        const plot = getPlotOfNode(document, node);

        expect(plot.title).toBe(expectedTitle);
    });
});

describe("a plot's edges of an event", () => {
    // e1 leads to e2 and to e3, and e2 leads to e3.
    const thePlot = () =>
        new PlotCell(
            "The door",
            [new PlotNode("e1", null), new PlotNode("e2", null), new PlotNode("e3", null)],
            [new PlotEdge("x1", "e1", "e2"), new PlotEdge("x2", "e1", "e3"), new PlotEdge("x3", "e2", "e3")],
            "",
            false,
            null,
            "p1",
        );

    it.each([
        ["none lead to the first event", new PlotNode("e1", null), []],
        ["one leads to an event", new PlotNode("e2", null), [new PlotEdge("x1", "e1", "e2")]],
        [
            "two lead to an event",
            new PlotNode("e3", null),
            [new PlotEdge("x2", "e1", "e3"), new PlotEdge("x3", "e2", "e3")],
        ],
    ] as const)("inbound are the edges that lead to the event: %s", (_, node, expected) => {
        const plot = thePlot();

        const inbound = plot.inboundEdges(node);

        expect(inbound).toEqual(expected);
    });

    it.each([
        [
            "two leave an event",
            new PlotNode("e1", null),
            [new PlotEdge("x1", "e1", "e2"), new PlotEdge("x2", "e1", "e3")],
        ],
        ["one leaves an event", new PlotNode("e2", null), [new PlotEdge("x3", "e2", "e3")]],
        ["none leave the last event", new PlotNode("e3", null), []],
    ] as const)("outbound are the edges that leave the event: %s", (_, node, expected) => {
        const plot = thePlot();

        const outbound = plot.outboundEdges(node);

        expect(outbound).toEqual(expected);
    });
});

describe("replacing a cell", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("The lantern had gone out.", false, null, "m1"),
            new MarkdownCell("The door stood open.", false, null, "m2"),
        ]);

    it("gives a new document with the cell in the place of the one with its id", () => {
        const document = writtenDocument();
        const lantern = document.cellWithId("m1") as MarkdownCell;
        const lit = lantern.withSource("The lantern was lit.");

        const replaced = document.withCell(lit);

        expect(replaced.cells.map((cell) => cell.source)).toEqual([
            "The lantern was lit.",
            "The door stood open.",
        ]);
        expect(replaced.text).toContain("The lantern was lit.");
    });

    it("leaves the document it is asked of as it was", () => {
        const document = writtenDocument();
        const cellsBefore = [...document.cells];
        const lit = new MarkdownCell("The lantern was lit.", false, null, "m1");

        document.withCell(lit);

        expect(document.cells).toEqual(cellsBefore);
    });

    it("gives the same cells when no cell has the id", () => {
        const document = writtenDocument();
        const bell = new MarkdownCell("A bell rang.", false, null, "m3");

        const replaced = document.withCell(bell);

        expect(replaced.cells).toEqual(document.cells);
    });
});

// The story: "She saw the door." in c2, "He heard the bell." in c3.
// The concept points at "the bell." in c3, the event at all of c3.
const SHE_SAW = new MarkdownCell("She saw the door.", false, null, "c2");
const HE_HEARD = new MarkdownCell("He heard the bell.", false, null, "c3");
const IT_RANG = new MarkdownCell("It rang.", false, null, "c4");
const THE_BELL = new SalientConceptCell(
    "Bell",
    [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
    "What he heard.",
    false,
    null,
    "k1",
);
const THE_PLOT = new PlotCell(
    "The bell",
    [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))],
    [],
    "",
    false,
    null,
    "p1",
);

describe("changing a document", () => {
    const writtenDocument = () => Document.fromCells([SHE_SAW, HE_HEARD, THE_BELL, THE_PLOT]);

    it.each([
        [
            "a word written in a cell before them leaves them",
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "a word of theirs written over keeps them",
            new MarkdownCell("He heard the bells.", false, null, "c3"),
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 19))],
            new StoryWordRange("c3", 0, 19),
        ],
        [
            "the words they point at deleted lose them",
            new MarkdownCell("He heard", false, null, "c3"),
            [],
            new StoryWordRange("c3", 0, 8),
        ],
    ] as const)(
        "with a cell keeps passages and events on their words: %s",
        (_, cell, expectedReferences, expectedWords) => {
            const document = writtenDocument();

            const newDocument = document.withCell(cell);
            const changed = withSynchronizedPassages(document, newDocument);

            const [concept] = new SalientConceptsIterator(changed);
            const [plot] = new PlotsIterator(changed);
            const [event] = plot.nodes;
            expect(concept.references).toEqual(expectedReferences);
            expect(event.storyWordRange).toEqual(expectedWords);
        },
    );

    it("has cells that are a copy that changes no document", () => {
        const document = writtenDocument();
        const cells = document.cells;

        // @ts-expect-error: a document's cells are read-only.
        cells.splice(0);

        expect(document.cells).toHaveLength(4);
    });

    it("has cells that cannot be set", () => {
        const document = writtenDocument();

        expect(() => {
            // @ts-expect-error: a document has no setter for its cells.
            document.cells = [];
        }).toThrow(TypeError);
    });

    it("has a path that cannot be set", () => {
        const document = writtenDocument();

        expect(() => {
            // @ts-expect-error: a document has no setter for its path.
            document.path = "elsewhere.author";
        }).toThrow(TypeError);
    });
});

describe("Document.withCells", () => {
    // The story: "She saw the door." in c2, "He heard the bell." in c3.
    // The concept points at "the bell." in c3, the event at all of c3.
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell(
                "Bell",
                [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
                "What he heard.",
                false,
                null,
                "k1",
            ),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
        ]);

    it.each<[string, Cell[], string]>([
        [
            "a cell added",
            [
                new MarkdownCell("She saw the door.", false, null, "c2"),
                new MarkdownCell("It rang.", false, null, "c4"),
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
            "She saw the door. It rang. He heard the bell.",
        ],
        [
            "a cell removed",
            [
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
            "He heard the bell.",
        ],
        [
            "the cells reordered",
            [
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new MarkdownCell("She saw the door.", false, null, "c2"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
            "He heard the bell. She saw the door.",
        ],
    ])("the story is told in the order of the cells: %s", (_, cells, expectedStory) => {
        const document = writtenDocument();

        const changed = document.withCells(cells);

        const storyWords = new StoryWordsIterator(changed);
        const words = Array.from(storyWords, (word) => word.text);
        const story = words.join(" ");
        expect(story).toBe(expectedStory);
    });

    it.each<[string, Cell[]]>([
        [
            "a cell is added",
            [
                new MarkdownCell("She saw the door.", false, null, "c2"),
                new MarkdownCell("It rang.", false, null, "c4"),
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
        ],
        [
            "a cell before them is removed",
            [
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
        ],
        [
            "the cells are reordered",
            [
                new MarkdownCell("He heard the bell.", false, null, "c3"),
                new MarkdownCell("She saw the door.", false, null, "c2"),
                new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
                new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            ],
        ],
    ])("passages and events keep their words when %s", (_, cells) => {
        const document = writtenDocument();

        const newDocument = document.withCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the bell.");
        expect(storyWords.text(event.storyWordRange!)).toBe("He heard the bell.");
    });

    it("passages and events lose the words of a removed cell", () => {
        const document = writtenDocument();

        const newDocument = document.withCells([
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
        ]);
        const changed = withSynchronizedPassages(document, newDocument);

        const [concept] = new SalientConceptsIterator(changed);
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(concept.references).toEqual([]);
        expect(event.storyWordRange).toBeNull();
    });

    it("a cell added points at the words it sets", () => {
        const document = writtenDocument();

        const newDocument = document.withCells([
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new SalientConceptCell("Door", [new SalientConceptReference("r2", new StoryWordRange("c2", 8, 17))], "What she saw.", false, null, "k2"),
        ]);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [, door] = new SalientConceptsIterator(changed);
        const [reference] = door.references;
        expect(storyWords.text(reference.storyWordRange)).toBe("the door.");
    });

    it.each<Cell[]>([
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
    ])("content is invariant under different ordering of the cells when prose before an event is rewritten: %#", (...cells) => {
        const document = writtenDocument();

        const newDocument = document.withCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the bell.");
        expect(storyWords.text(event.storyWordRange!)).toBe("He heard the bell.");
    });

    it.each<Cell[]>([
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
        [
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 22))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the door.", false, null, "c2"),
            new MarkdownCell("He heard the old bell.", false, null, "c3"),
        ],
    ])("content is invariant under different ordering of the cells when the event's own prose is rewritten: %#", (...cells) => {
        const document = writtenDocument();

        const newDocument = document.withCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [event] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the old bell.");
        expect(storyWords.text(event.storyWordRange!)).toBe("He heard the old bell.");
    });

    it.each<Cell[]>([
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
        [
            new PlotCell("The bell", [new PlotNode("n-bell", new StoryWordRange("c3", 0, 18)), new PlotNode("n-door", new StoryWordRange("c2", 8, 21))], [], "", false, null, "p1"),
            new SalientConceptCell("Bell", [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))], "What he heard.", false, null, "k1"),
            new MarkdownCell("She saw the old door.", false, null, "c2"),
            new MarkdownCell("He heard the bell.", false, null, "c3"),
        ],
    ])("content is invariant under different ordering of the cells when a new event is set against new prose: %#", (...cells) => {
        const document = writtenDocument();

        const newDocument = document.withCells(cells);
        const changed = withSynchronizedPassages(document, newDocument);

        const storyWords = new StoryWordsIterator(changed);
        const [concept] = new SalientConceptsIterator(changed);
        const [reference] = concept.references;
        const [plot] = new PlotsIterator(changed);
        const [bell, door] = plot.nodes;
        expect(storyWords.text(reference.storyWordRange)).toBe("the bell.");
        expect(storyWords.text(bell.storyWordRange!)).toBe("He heard the bell.");
        expect(storyWords.text(door.storyWordRange!)).toBe("the old door.");
    });
});

describe("a cell's collections", () => {
    it("of a plot, its events and edges, are its own", () => {
        const nodes = [new PlotNode("e1", null)];
        const edges = [new PlotEdge("x1", "e1", "e1")];
        const plot = new PlotCell("The door", nodes, edges);

        nodes.splice(0);
        edges.splice(0);

        expect(plot.nodes).toEqual([new PlotNode("e1", null)]);
        expect(plot.edges).toEqual([new PlotEdge("x1", "e1", "e1")]);
    });

    it("of a concept, its references, are its own", () => {
        const references = [new SalientConceptReference("r1", new StoryWordRange("c2", 0, 7))];
        const concept = new SalientConceptCell("Door", references);

        references.splice(0);

        expect(concept.references).toEqual([new SalientConceptReference("r1", new StoryWordRange("c2", 0, 7))]);
    });

    it("of an unknown cell, its attributes, are its own", () => {
        const attrs: Record<string, string> = { attribution: "Anon" };
        const cell = new UnknownCell("epigraph", attrs);

        attrs.attribution = "Someone";

        expect(cell.attrs).toEqual({ attribution: "Anon" });
    });

    it("of a plot, its events, cannot be changed in place", () => {
        const plot = new PlotCell("The door", [new PlotNode("e1", null)]);

        expect(() => {
            // @ts-expect-error: a plot's events are read-only.
            plot.nodes.push(new PlotNode("e2", null));
        }).toThrow(TypeError);
    });

    it("of a plot, its edges, cannot be changed in place", () => {
        const plot = new PlotCell("The door", [new PlotNode("e1", null)], [new PlotEdge("x1", "e1", "e1")]);

        expect(() => {
            // @ts-expect-error: a plot's edges are read-only.
            plot.edges.splice(0);
        }).toThrow(TypeError);
    });

    it("of a concept, its references, cannot be changed in place", () => {
        const concept = new SalientConceptCell("Door", [
            new SalientConceptReference("r1", new StoryWordRange("c2", 0, 7)),
        ]);

        expect(() => {
            // @ts-expect-error: a concept's references are read-only.
            concept.references.splice(0);
        }).toThrow(TypeError);
    });

    it("of an unknown cell, its attributes, cannot be changed in place", () => {
        const cell = new UnknownCell("epigraph", { attribution: "Anon" });

        expect(() => {
            // @ts-expect-error: an unknown cell's attributes are read-only.
            cell.attrs.attribution = "Someone";
        }).toThrow(TypeError);
    });
});

describe("changing a section", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new ChapterCell("One", "", false, null, "ch1"),
            SHE_SAW,
            new ChapterCell("Two", "", false, null, "ch2"),
            HE_HEARD,
            THE_BELL,
            THE_PLOT,
        ]);

    it.each([
        [
            "moved up takes its passages and events with it",
            moveTheSectionUp,
            "ch2",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "moved down leaves the passages and events after it",
            moveTheSectionDown,
            "ch1",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        [
            "removed leaves the passages and events after it",
            removeTheSection,
            "ch1",
            [new SalientConceptReference("r1", new StoryWordRange("c3", 9, 18))],
            new StoryWordRange("c3", 0, 18),
        ],
        ["removed loses the passages and events in it", removeTheSection, "ch2", [], null],
    ] as const)(
        "keeps passages and events on their words: %s",
        (_, change, cellId, expectedReferences, expectedWords) => {
            const document = writtenDocument();

            const changed = change(document, cellId);

            const [concept] = new SalientConceptsIterator(changed);
            const [plot] = new PlotsIterator(changed);
            const [event] = plot.nodes;
            expect(concept.references).toEqual(expectedReferences);
            expect(event.storyWordRange).toEqual(expectedWords);
        },
    );
});

describe("getting a cell", () => {
    const writtenDocument = () =>
        Document.fromCells([
            new MarkdownCell("The lantern had gone out.", false, null, "m1"),
            new UnknownCell("epigraph", {}, "A line.", false, null, "e1"),
            new UnknownCell("epigraph", {}, "Another line.", false, null, "e2"),
        ]);

    it("gives a cell of a known type", () => {
        const document = writtenDocument();

        const found = document.getCell(MarkdownCell, "markdown");

        expect(found).toEqual(
            expect.objectContaining({ uniqueId: "m1", source: "The lantern had gone out." }),
        );
    });

    it.each([
        [
            "the first of two cells of the kind",
            "epigraph",
            expect.objectContaining({ uniqueId: "e1", source: "A line." }),
        ],
        ["none when no cell has the kind", "dedication", undefined],
        ["none when the cell of the kind is of another type", "markdown", undefined],
    ] as const)("gives the first unknown cell with the kind: %s", (_, kind, expected) => {
        const document = writtenDocument();

        const found = document.getCell(UnknownCell, kind);

        expect(found).toEqual(expected);
    });
});

describe("a plot's concepts", () => {
    const THE_STORY = [
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->',
        "",
        "A mother puts her child first.",
        '<!-- cell: salient-concept id="k2" title="The promise" -->',
        "",
        "A promise is kept whatever it costs.",
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" concepts="k2, k1" -->',
        "",
        '<ol title="How Captain Varn gave her life to buy her daughter time.">',
        "</ol>",
        "",
    ].join("\n");

    it("are the salient concepts the plot references, in its order", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const concepts = plot.concepts(document);

        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it("leave out a concept the document no longer has", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const [motherhood] = new SalientConceptsIterator(document);
        const withoutThePromise = Document.fromCells([motherhood, plot]);

        const concepts = plot.concepts(withoutThePromise);

        expect(concepts).toEqual([motherhood]);
    });

    it("are the ones given when replaced", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const [motherhood] = new SalientConceptsIterator(document);

        const referencing = plot.withConcepts([motherhood]);

        const concepts = referencing.concepts(document);
        expect(concepts).toEqual([motherhood]);
    });

    it("are written into the plot's marker", () => {
        const motherhood = new SalientConceptCell("Motherhood", [], "", false, null, "k1");
        const promise = new SalientConceptCell("The promise", [], "", false, null, "k2");
        const plot = new PlotCell("The door", [], [], "She finds the door.", false, null, "p1");

        const referencing = plot.withConcepts([motherhood, promise]);

        const written = Document.fromCells([referencing]).text;

        expect(written).toBe(
            [
                '<!-- cell: plot id="p1" title="The door" concepts="k1, k2" -->',
                "",
                '<ol title="She finds the door.">',
                "</ol>",
                "",
            ].join("\n"),
        );
    });

    it("are kept when the body is rewritten", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const rewritten = plot.withSource('<ol title="A mother.">\n</ol>');

        const concepts = rewritten.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it("are kept when the plot is retitled", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const retitled = plot.withTitle("A mother");

        const concepts = retitled.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([retitled.title, concepts]).toEqual(["A mother", [promise, motherhood]]);
    });

    it("are kept when the events change", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const nodes = [new PlotNode("e1", null, "1", "h1", [], "Varn calls her daughter.")];

        const withTheNodes = plot.withNodes(nodes);

        const concepts = withTheNodes.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([withTheNodes.nodes, concepts]).toEqual([nodes, [promise, motherhood]]);
    });

    it("are kept when the edges change", () => {
        const document = new Document(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const edges = [new PlotEdge("x1", "e1", "e2")];

        const withTheEdges = plot.withEdges(edges);

        const concepts = withTheEdges.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([withTheEdges.edges, concepts]).toEqual([edges, [promise, motherhood]]);
    });
});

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

describe("the story text of a document", () => {
    it.each([
        {
            words: "within a cell",
            text: "<!-- cell: markdown -->\n\nShe saw the door.\n",
            startWordIdx: 2,
            endWordIdx: 3,
            storyText: "the door.",
        },
        {
            words: "of one word",
            text: "<!-- cell: markdown -->\n\nShe saw the door.\n",
            startWordIdx: 0,
            endWordIdx: 0,
            storyText: "She",
        },
        {
            words: "across paragraphs of a cell",
            text: "<!-- cell: markdown -->\n\nShe saw the door.\n\nHe heard the bell.\n",
            startWordIdx: 2,
            endWordIdx: 5,
            storyText: "the door.\n\nHe heard",
        },
        {
            words: "past cells other than markdown, which hold no story words",
            text: '<!-- cell: chapter title="One Night" -->\n\n<!-- cell: markdown -->\n\nShe saw the door.\n\n<!-- cell: note -->\n\nNot a story word.\n\n<!-- cell: markdown -->\n\nHe heard the bell.\n',
            startWordIdx: 4,
            endWordIdx: 4,
            storyText: "He",
        },
        {
            words: "around a run without a letter or a digit, which is not a word",
            text: "<!-- cell: markdown -->\n\nShe — saw 2 doors.\n",
            startWordIdx: 0,
            endWordIdx: 2,
            storyText: "She — saw 2",
        },
        {
            words: "after a run of letters outside ascii alone, which is not a word",
            text: "<!-- cell: markdown -->\n\nShe saw é café.\n",
            startWordIdx: 2,
            endWordIdx: 2,
            storyText: "café.",
        },
        {
            words: "after the words of a comment in a markdown cell, which are story words",
            text: "<!-- cell: markdown -->\n\nShe saw <!-- a note --> the door.\n",
            startWordIdx: 4,
            endWordIdx: 5,
            storyText: "the door.",
        },
    ])(
        "is the text the story words $words cover",
        ({ text, startWordIdx, endWordIdx, storyText }) => {
            const document = new Document(text);
            const storyWords = new StoryWordsIterator(document);
            const words = Array.from(storyWords);
            const firstWord = words[startWordIdx];
            const lastWord = words[endWordIdx];
            const range = new StoryWordRange(
                firstWord.cellId,
                firstWord.startCharacterOffsetInCell,
                lastWord.endCharacterOffsetInCell,
            );

            const textCovered = storyWords.text(range);

            expect(textCovered).toBe(storyText);
        },
    );
});

function storyWhereSheSaw(): Document {
    return new Document(
        [
            '<!-- cell: chapter title="One" id="c1" -->',
            "",
            '<!-- cell: markdown id="c2" -->',
            "",
            "She saw the door.",
            "",
            '<!-- cell: note id="n1" -->',
            "",
            "<!--\nNot a story word.\n-->",
            "",
            '<!-- cell: markdown id="c3" -->',
            "",
            "He heard the bell.",
            "",
        ].join("\n"),
    );
}

describe("the story's words", () => {
    it("are the words of the markdown cells, numbered across them", () => {
        const storyWords = new StoryWordsIterator(storyWhereSheSaw());

        const words = Array.from(storyWords, (word) => word.text);

        expect(words).toEqual([
            "She",
            "saw",
            "the",
            "door.",
            "He",
            "heard",
            "the",
            "bell.",
        ]);
    });

    it("know where in their cell they stand", () => {
        const storyWords = new StoryWordsIterator(storyWhereSheSaw());

        const words = Array.from(storyWords);

        expect(words[5]).toEqual(new StoryWord(5, "c3", "heard", 3, 8));
    });
});

describe("the text a range of story words covers", () => {
    it("is one span in the cell the range stands in", () => {
        const storyWords = new StoryWordsIterator(storyWhereSheSaw());
        const range = new StoryWordRange("c2", 8, 17);

        const spans = storyWords.spans(range);

        expect(spans).toEqual([
            new StoryTextSpan("c2", 8, 17),
        ]);
    });
});

describe("the story words a selection covers", () => {
    it("are every word the selection touches in its cell", () => {
        const storyWords = new StoryWordsIterator(storyWhereSheSaw());

        const range = storyWords.rangeBetween("c3", 4, 10);

        expect(range).toEqual(new StoryWordRange("c3", 3, 12));
    });

    it("are none when the selection touches no word", () => {
        const storyWords = new StoryWordsIterator(storyWhereSheSaw());

        const range = storyWords.rangeBetween("c1", 0, 3);

        expect(range).toBeNull();
    });
});

describe("standing outside the story", () => {
    it.each([
        ["a character", "character", true],
        ["a place", "place", true],
        ["a salient concept", "salient-concept", true],
        ["a plot", "plot", true],
        ["a chapter", "chapter", false],
        ["a markdown cell", "markdown", false],
    ] as const)("is said of the kinds that tell no story: %s", (_, kind, expected) => {
        const standsOutside = standsOutsideTheStory(kind);

        expect(standsOutside).toBe(expected);
    });
});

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
        const document = new Document(THE_STORY);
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
        const plot = new PlotCell("The door", [], [], "", false, null, "p1", [], ["v1", "d1"]);

        const changed = change(plot);

        expect(changed.characterIds).toEqual(["v1", "d1"]);
    });

    it("are written into the plot's marker", () => {
        const varn = new CharacterCell("Captain Varn", "", false, null, "v1");
        const lia = new CharacterCell("Lia", "", false, null, "d1");
        const plot = new PlotCell("The door", [], [], "She finds the door.", false, null, "p1");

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

describe("a character's concepts", () => {
    const THE_STORY = [
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->',
        "",
        '<!-- cell: salient-concept id="k2" title="The promise" -->',
        "",
        '<!-- cell: character id="v1" title="Captain Varn" concepts="k2, v1, x9, k1" -->',
        "",
        "She left the fleet.",
        "",
    ].join("\n");

    it("are the salient concepts the character supports, in its order, leaving out what is no concept", () => {
        const document = new Document(THE_STORY);
        const varn = document.cellWithId("v1") as CharacterCell;

        const concepts = varn.concepts(document);

        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it.each([
        ["its backstory is rewritten", (character: CharacterCell) => character.withSource("She came back.")],
        ["it is folded", (character: CharacterCell) => character.withFolded(true)],
    ])("are kept when %s", (_, change) => {
        const character = new CharacterCell("Captain Varn", "", false, null, "v1", ["k1", "k2"]);

        const changed = change(character);

        expect(changed.conceptIds).toEqual(["k1", "k2"]);
    });

    it("are written into the character's marker", () => {
        const motherhood = new SalientConceptCell("Motherhood", [], "", false, null, "k1");
        const character = new CharacterCell("Captain Varn", "She left the fleet.", false, null, "v1");

        const supporting = character.withConcepts([motherhood]);

        const written = Document.fromCells([supporting]).text;
        expect(written).toBe(
            [
                '<!-- cell: character id="v1" title="Captain Varn" concepts="k1" -->',
                "",
                "She left the fleet.",
                "",
            ].join("\n"),
        );
    });
});

describe("a place's parent", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: character id="v1" title="Varn" -->',
        "",
    ].join("\n");

    it.each([
        ["the place of its id", "en", "en"],
        ["none when no cell has its id", "x9", undefined],
        ["none when the cell of its id is not a place", "v1", undefined],
        ["none when it names none", "", undefined],
    ])("is %s", (_, parentId, expected) => {
        const document = new Document(THE_STORY);
        const place = new PlaceCell("The lane", "", false, null, "l1", parentId);

        const parent = place.parent(document);

        expect(parent?.uniqueId).toBe(expected);
    });

    it.each([
        ["the place given", new PlaceCell("England", "", false, null, "en"), "en"],
        ["none, given none", null, ""],
    ])("is %s when replaced", (_, parent, expected) => {
        const place = new PlaceCell("Hollowmere village", "", false, null, "hv", "x9");

        const placed = place.withParent(parent);

        expect(placed.parentId).toBe(expected);
    });

    it.each([
        ["its description is rewritten", (place: PlaceCell) => place.withSource("A village of weavers.")],
        ["it is folded", (place: PlaceCell) => place.withFolded(true)],
    ])("is kept when %s", (_, change) => {
        const place = new PlaceCell("Hollowmere village", "", false, null, "hv", "en");

        const changed = change(place);

        expect(changed.parentId).toBe("en");
    });

    it("is written into the place's marker", () => {
        const england = new PlaceCell("England", "", false, null, "en");
        const village = new PlaceCell("Hollowmere village", "A village of weavers.", false, null, "hv");

        const placed = village.withParent(england);

        const written = Document.fromCells([placed]).text;
        expect(written).toBe(
            [
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
                "",
                "A village of weavers.",
                "",
            ].join("\n"),
        );
    });
});

describe("a place's ancestors", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["every place up to the outermost, the nearest first", "hv", ["hv", "en"]],
        ["none for the outermost", "", []],
        ["none when its parent is gone", "x9", []],
        ["none when the places it lies within lie within one another in a circle", "a", []],
    ])("are %s", (_, parentId, expected) => {
        const document = new Document(THE_STORY);
        const place = new PlaceCell("The lane", "", false, null, "ln", parentId);

        const ancestors = place.ancestors(document);

        expect(ancestors.map((ancestor) => ancestor.uniqueId)).toEqual(expected);
    });
});

describe("a document's places", () => {
    it.each([
        [
            "the places that lie within no other, in the order of the story",
            [
                '<!-- cell: place id="en" title="England" -->',
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
                '<!-- cell: place id="ws" title="Westmarch" -->',
            ],
            ["en", "ws"],
        ],
        [
            "the places whose parent is gone or that lie within one another in a circle",
            [
                '<!-- cell: place id="o" title="Orbit" parent="x9" -->',
                '<!-- cell: place id="a" title="A" parent="b" -->',
                '<!-- cell: place id="b" title="B" parent="a" -->',
            ],
            ["o", "a", "b"],
        ],
    ])("are %s", (_, written, expected) => {
        const document = new Document(written.join("\n\n"));

        const topLevelPlaces = new TopLevelPlacesIterator(document);
        const places = [...topLevelPlaces];

        expect(places.map((place) => place.uniqueId)).toEqual(expected);
    });
});

describe("a place's children", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->',
        "",
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["the places whose parent it is, in the order of the story", "en", ["hv", "hg"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = new Document(THE_STORY);
        const place = new PlaceCell("", "", false, null, placeId);

        const children = place.children(document);

        expect(children.map((child) => child.uniqueId)).toEqual(expected);
    });
});

describe("the places within a place", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->',
        "",
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->',
        "",
        '<!-- cell: place id="mk" title="The market" parent="hg" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["every one, breadth first", "en", ["hv", "hg", "ln", "mk"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = new Document(THE_STORY);
        const place = new PlaceCell("", "", false, null, placeId);

        const placesBreadthFirst = new BreadthFirstPlacesIterator(document, place);

        expect(Array.from(placesBreadthFirst, (nested) => nested.uniqueId)).toEqual(expected);
    });

    it.each([
        ["every one, depth first", "en", ["hv", "ln", "hg", "mk"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = new Document(THE_STORY);
        const place = new PlaceCell("", "", false, null, placeId);

        const placesDepthFirst = new DepthFirstPlacesIterator(document, place);

        expect(Array.from(placesDepthFirst, (nested) => nested.uniqueId)).toEqual(expected);
    });
});
