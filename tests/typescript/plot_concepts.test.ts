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

        const referencing = plot.withConcepts([motherhood]);

        const concepts = referencing.concepts(document);
        expect(concepts).toEqual([motherhood]);
    });

    it("are written into the plot's marker", () => {
        const motherhood = new SalientConceptCell("Motherhood", [], "", false, "k1");
        const promise = new SalientConceptCell("The promise", [], "", false, "k2");
        const plot = new PlotCell("The door", [], [], "She finds the door.", false, "p1");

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
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const rewritten = plot.withSource('<ol title="A mother.">\n</ol>');

        const concepts = rewritten.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it("are kept when the plot is retitled", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);

        const retitled = plot.withTitle("A mother");

        const concepts = retitled.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([retitled.title, concepts]).toEqual(["A mother", [promise, motherhood]]);
    });

    it("are kept when the events change", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const nodes = [new PlotNode("e1", null, "1", "h1", [], "Varn calls her daughter.")];

        const withTheNodes = plot.withNodes(nodes);

        const concepts = withTheNodes.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([withTheNodes.nodes, concepts]).toEqual([nodes, [promise, motherhood]]);
    });

    it("are kept when the edges change", () => {
        const document = Document.deserialize(THE_STORY);
        const [plot] = new PlotsIterator(document);
        const edges = [new PlotEdge("x1", "e1", "e2")];

        const withTheEdges = plot.withEdges(edges);

        const concepts = withTheEdges.concepts(document);
        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect([withTheEdges.edges, concepts]).toEqual([edges, [promise, motherhood]]);
    });
});
