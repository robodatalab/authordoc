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
        const containsEdge = plot.edges.some(
            (plotEdge) =>
                plotEdge.edgeId === edge.edgeId &&
                plotEdge.fromNodeId === edge.fromNodeId &&
                plotEdge.toNodeId === edge.toNodeId,
        );
        if (containsEdge) {
            return plot;
        }
    }
    throw new Error(edge.edgeId);
}

export function getPlotOfNode(document: Document, node: PlotNode): PlotCell {
    const plots = new PlotsIterator(document);
    for (const plot of plots) {
        const containsNode = plot.nodes.some(
            (plotNode) =>
                plotNode.nodeId === node.nodeId &&
                plotNode.storyWordRange?.cellId ===
                    node.storyWordRange?.cellId &&
                plotNode.storyWordRange?.start ===
                    node.storyWordRange?.start &&
                plotNode.storyWordRange?.end ===
                    node.storyWordRange?.end &&
                plotNode.timestamp === node.timestamp &&
                plotNode.placeId === node.placeId &&
                plotNode.characterIds.length ===
                    node.characterIds.length &&
                plotNode.characterIds.every(
                    (characterId, at) => characterId === node.characterIds[at],
                ) &&
                plotNode.summary === node.summary,
        );
        if (containsNode) {
            return plot;
        }
    }
    throw new Error(node.nodeId);
}
