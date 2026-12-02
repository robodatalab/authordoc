import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import {
    PlotCell,
    PlotEdge,
    PlotNode,
} from "../../typescript/storydoc/cells/plot_cell";
import {
    getPlotOfEdge,
    getPlotOfNode,
} from "../../typescript/iterators/plots_iterator";

describe("a plot's edges", () => {
    it("belong to the plot that has them", () => {
        const theDoor = new PlotCell(
            "The door",
            [new PlotNode("e1", null), new PlotNode("e2", null)],
            [new PlotEdge("x1", "e1", "e2")],
            "",
            false,
            "p1",
        );
        const theBell = new PlotCell(
            "The bell",
            [new PlotNode("e3", null), new PlotNode("e4", null)],
            [new PlotEdge("x2", "e3", "e4")],
            "",
            false,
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
                "p1",
            ),
            new PlotCell(
                "The bell",
                [new PlotNode("e3", null), new PlotNode("e4", null)],
                [new PlotEdge("x2", "e3", "e4")],
                "",
                false,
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
