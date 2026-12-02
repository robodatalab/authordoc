import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { SalientConceptCell } from "../../typescript/storydoc/cells/salient_concept_cell";
import {
    PlotCell,
    PlotEdge,
    PlotNode,
} from "../../typescript/storydoc/cells/plot_cell";
import { PlotsIterator } from "../../typescript/iterators/plots_iterator";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";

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
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const concepts = plot.concepts(document);

        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it("leave out a concept the document no longer has", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const [motherhood] = new SalientConceptsIterator(document);
        const withoutThePromise = Document.fromCells([motherhood, plot]);

        const concepts = plot.concepts(withoutThePromise);

        expect(concepts).toEqual([motherhood]);
    });

    it("are the ones given when replaced", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const [motherhood] = new SalientConceptsIterator(document);

        plot.setConcepts([motherhood]);

        const concepts = plot.concepts(document);
        expect(concepts).toEqual([motherhood]);
    });

    it("are written into the plot's marker", () => {
        const motherhood = new SalientConceptCell("Motherhood", [], "", false, "k1");
        const promise = new SalientConceptCell("The promise", [], "", false, "k2");
        const plot = new PlotCell("The door", [], [], "She finds the door.", false, "p1");

        plot.setConcepts([motherhood, promise]);

        const written = Document.fromCells([plot]).text;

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

    it("are kept when the plot is retitled", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);

        plot.setTitle("A mother");

        const concepts = plot.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([plot.title, concepts]).toEqual(["A mother", [promise, motherhood]]);
    });

    it("are kept when the events change", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const nodes = [new PlotNode("e1", null, "1", "h1", [], "Varn calls her daughter.")];

        plot.setNodes(nodes);

        const concepts = plot.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([plot.nodes, concepts]).toEqual([nodes, [promise, motherhood]]);
    });

    it("are kept when the edges change", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const edges = [new PlotEdge("x1", "e1", "e2")];

        plot.setEdges(edges);

        const concepts = plot.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([plot.edges, concepts]).toEqual([edges, [promise, motherhood]]);
    });
});
