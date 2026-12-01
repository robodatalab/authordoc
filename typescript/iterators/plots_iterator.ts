import { PlotCell } from "../storydoc/cells/plot_cell";
import type { PlotEdge, PlotNode } from "../storydoc/cells/plot_cell";
import type { Document } from "../storydoc/storydoc";

export class PlotsIterator implements Iterable<PlotCell> {
    constructor(private readonly document: Document) {}

    *[Symbol.iterator](): Iterator<PlotCell> {
        for (const cell of this.document.cells) {
            if (cell instanceof PlotCell) {
                yield cell;
            }
        }
    }
}

export function getPlotOfEdge(document: Document, edge: PlotEdge): PlotCell {
    const plots = new PlotsIterator(document);
    for (const plot of plots) {
        const holdsTheEdge = plot.edges.some(
            (edgeOfThePlot) =>
                edgeOfThePlot.edgeId === edge.edgeId &&
                edgeOfThePlot.fromNodeId === edge.fromNodeId &&
                edgeOfThePlot.toNodeId === edge.toNodeId,
        );
        if (holdsTheEdge) {
            return plot;
        }
    }
    throw new Error(edge.edgeId);
}

export function getPlotOfNode(document: Document, node: PlotNode): PlotCell {
    const plots = new PlotsIterator(document);
    for (const plot of plots) {
        const holdsTheNode = plot.nodes.some(
            (nodeOfThePlot) =>
                nodeOfThePlot.nodeId === node.nodeId &&
                nodeOfThePlot.storyWordRange?.cellId ===
                    node.storyWordRange?.cellId &&
                nodeOfThePlot.storyWordRange?.start ===
                    node.storyWordRange?.start &&
                nodeOfThePlot.storyWordRange?.end ===
                    node.storyWordRange?.end &&
                nodeOfThePlot.timestamp === node.timestamp &&
                nodeOfThePlot.placeId === node.placeId &&
                nodeOfThePlot.characterIds.length ===
                    node.characterIds.length &&
                nodeOfThePlot.characterIds.every(
                    (characterId, at) => characterId === node.characterIds[at],
                ) &&
                nodeOfThePlot.summary === node.summary,
        );
        if (holdsTheNode) {
            return plot;
        }
    }
    throw new Error(node.nodeId);
}
