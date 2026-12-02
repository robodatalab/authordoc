import unittest

from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotEdge, PlotNode
from authordoc.storydoc.cells.salient_concept_cell import SalientConceptCell


class PlotConcepts(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->\n'
        '\n'
        'A mother puts her child first.\n'
        '<!-- cell: salient-concept id="k2" title="The promise" -->\n'
        '\n'
        'A promise is kept whatever it costs.\n'
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" concepts="k2, k1" -->\n'
        '\n'
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        '</ol>\n'
    )

    def test_are_the_salient_concepts_the_plot_references_in_its_order(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        concepts = plot.concepts(document)

        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    def test_leave_out_a_concept_the_document_no_longer_has(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        motherhood, _ = SalientConceptsIterator(document)
        without_the_promise = Document.from_cells([motherhood, plot])

        concepts = plot.concepts(without_the_promise)

        self.assertEqual(concepts, [motherhood])

    def test_are_the_ones_given_when_replaced(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        motherhood, _ = SalientConceptsIterator(document)

        referencing = plot.with_concepts([motherhood])

        concepts = referencing.concepts(document)
        self.assertEqual(concepts, [motherhood])

    def test_are_written_into_the_plots_marker(self) -> None:
        motherhood = SalientConceptCell("Motherhood", [], "", False, "k1")
        promise = SalientConceptCell("The promise", [], "", False, "k2")
        plot = PlotCell("The door", [], [], "She finds the door.", False, "p1")

        referencing = plot.with_concepts([motherhood, promise])

        written = Document.from_cells([referencing]).text

        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" concepts="k1, k2" -->\n'
            '\n'
            '<ol title="She finds the door.">\n'
            '</ol>\n',
        )

    def test_are_kept_when_the_body_is_rewritten(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        rewritten = plot.with_source('<ol title="A mother.">\n</ol>')

        concepts = rewritten.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    def test_are_kept_when_the_plot_is_retitled(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        retitled = plot.with_title("A mother")

        concepts = retitled.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((retitled.title, concepts), ("A mother", [promise, motherhood]))

    def test_are_kept_when_the_events_change(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        nodes = (PlotNode("e1", None, "1", "h1", [], "Varn calls her daughter."),)

        with_the_nodes = plot.with_nodes(nodes)

        concepts = with_the_nodes.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((with_the_nodes.nodes, concepts), (nodes, [promise, motherhood]))

    def test_are_kept_when_the_edges_change(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)
        edges = (PlotEdge("x1", "e1", "e2"),)

        with_the_edges = plot.with_edges(edges)

        concepts = with_the_edges.concepts(document)
        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual((with_the_edges.edges, concepts), (edges, [promise, motherhood]))
