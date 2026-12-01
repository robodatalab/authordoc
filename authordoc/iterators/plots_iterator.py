from __future__ import annotations

from collections.abc import Iterator

from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


class PlotsIterator:
    def __init__(self, document: storydoc.Document) -> None:
        self._document = document

    def __iter__(self) -> Iterator[cells.PlotCell]:
        for cell in self._document.cells:
            if isinstance(cell, cells.PlotCell):
                yield cell


def get_plot_of_edge(document: storydoc.Document, edge: cells.PlotEdge) -> cells.PlotCell:
    plots = PlotsIterator(document)
    plot = next(plot for plot in plots if edge in plot.edges)
    return plot


def get_plot_of_node(document: storydoc.Document, node: cells.PlotNode) -> cells.PlotCell:
    plots = PlotsIterator(document)
    plot = next(plot for plot in plots if node in plot.nodes)
    return plot
