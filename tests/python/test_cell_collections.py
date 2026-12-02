import unittest

from authordoc.storydoc.cells.plot_cell import PlotCell, PlotEdge, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange
from authordoc.storydoc.cells.unknown_cell import UnknownCell


class ACellsCollections(unittest.TestCase):
    def test_a_plot_keeps_its_own_events_and_edges(self) -> None:
        nodes = [PlotNode("e1", None)]
        edges = [PlotEdge("x1", "e1", "e1")]
        plot = PlotCell("The door", nodes, edges)

        nodes.clear()
        edges.clear()

        self.assertEqual(plot.nodes, (PlotNode("e1", None),))
        self.assertEqual(plot.edges, (PlotEdge("x1", "e1", "e1"),))

    def test_a_concept_keeps_its_own_references(self) -> None:
        references = [SalientConceptReference("r1", StoryWordRange("c2", 0, 7))]
        concept = SalientConceptCell("Door", references)

        references.clear()

        self.assertEqual(concept.references, (SalientConceptReference("r1", StoryWordRange("c2", 0, 7)),))

    def test_an_unknown_cell_keeps_its_own_attributes(self) -> None:
        attrs = {"attribution": "Anon"}
        cell = UnknownCell("epigraph", attrs)

        attrs.clear()

        self.assertEqual(cell.attrs, {"attribution": "Anon"})

    def test_a_plots_events_cannot_be_changed_in_place(self) -> None:
        plot = PlotCell("The door", [PlotNode("e1", None)])

        with self.assertRaises(AttributeError):
            plot.nodes.append(PlotNode("e2", None))  # type: ignore[attr-defined]

    def test_a_plots_edges_cannot_be_changed_in_place(self) -> None:
        plot = PlotCell("The door", [PlotNode("e1", None)], [PlotEdge("x1", "e1", "e1")])

        with self.assertRaises(AttributeError):
            plot.edges.clear()  # type: ignore[attr-defined]

    def test_a_concepts_references_cannot_be_changed_in_place(self) -> None:
        concept = SalientConceptCell("Door", [SalientConceptReference("r1", StoryWordRange("c2", 0, 7))])

        with self.assertRaises(AttributeError):
            concept.references.clear()  # type: ignore[attr-defined]

    def test_an_unknown_cells_attributes_cannot_be_changed_in_place(self) -> None:
        cell = UnknownCell("epigraph", {"attribution": "Anon"})

        with self.assertRaises(TypeError):
            cell.attrs["attribution"] = "Someone"  # type: ignore[index]
