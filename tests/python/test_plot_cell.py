import unittest

from parameterized import parameterized

from authordoc.iterators.plots_iterator import PlotsIterator, get_plot_of_edge, get_plot_of_node
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotEdge, PlotNode
from authordoc.storydoc.cells.story_word_range import StoryWordRange


class Plots(unittest.TestCase):
    @parameterized.expand([
        (
            "no_plots",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n',
            [],
        ),
        (
            "a_plot_without_nodes_or_edges",
            '<!-- cell: markdown -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="The door" -->\n'
            '\n'
            'She finds the door.\n',
            [PlotCell("The door", [], [], "She finds the door.", False, "k1")],
        ),
        (
            "nodes_in_the_order_they_are_written",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: markdown id="m2" -->\n'
            '\n'
            'He heard the bell.\n'
            '\n'
            '<!-- cell: plot id="k1" title="The bell" nodes="n-bell:m2:9-18, n-door:m1:8-17" -->\n'
            '\n'
            'He hears the bell.\n',
            [
                PlotCell("The bell", [
                        PlotNode("n-bell", StoryWordRange("m2", 9, 18)),
                        PlotNode("n-door", StoryWordRange("m1", 8, 17)),
                    ], [], "He hears the bell.", False, "k1")
            ],
        ),
        (
            "edges_from_one_node_to_another",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="Seeing" nodes="n-she:m1:0-3, n-saw:m1:4-7, n-door:m1:8-17" '
            'edges="e-1:n-she>n-saw, e-2:n-she>n-door, e-3:n-saw>n-door" -->\n',
            [
                PlotCell("Seeing", [
                        PlotNode("n-she", StoryWordRange("m1", 0, 3)),
                        PlotNode("n-saw", StoryWordRange("m1", 4, 7)),
                        PlotNode("n-door", StoryWordRange("m1", 8, 17)),
                    ], [
                        PlotEdge("e-1", "n-she", "n-saw"),
                        PlotEdge("e-2", "n-she", "n-door"),
                        PlotEdge("e-3", "n-saw", "n-door"),
                    ], "", False, "k1")
            ],
        ),
        (
            "entries_that_are_not_nodes_or_edges_are_left_out",
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: plot id="k1" title="Seeing" nodes="n-she:m1:0-3, 2-3" edges="e-1:n-she, e-2:n-she>n-she" -->\n',
            [
                PlotCell("Seeing", [PlotNode("n-she", StoryWordRange("m1", 0, 3))], [PlotEdge("e-2", "n-she", "n-she")], "", False, "k1")
            ],
        ),
    ])
    def test_are_read_with_their_nodes_and_edges(
        self, _, text: str, expected: list[PlotCell]
    ) -> None:
        document = Document.deserialize(text)

        plots_iterator = PlotsIterator(document)

        plots = list(plots_iterator)

        self.assertEqual(plots, expected)


class PlotEdges(unittest.TestCase):
    def test_belong_to_the_plot_that_has_them(self) -> None:
        the_door = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None)],
            [PlotEdge("x1", "e1", "e2")],
            "",
            False,
            "p1",
        )
        the_bell = PlotCell(
            "The bell",
            [PlotNode("e3", None), PlotNode("e4", None)],
            [PlotEdge("x2", "e3", "e4")],
            "",
            False,
            "p2",
        )
        document = Document.from_cells([the_door, the_bell])

        plot = get_plot_of_edge(document, PlotEdge("x2", "e3", "e4"))

        self.assertEqual(plot.title, "The bell")


class PlotNodes(unittest.TestCase):
    def setUp(self) -> None:
        the_door = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None)],
            [PlotEdge("x1", "e1", "e2")],
            "",
            False,
            "p1",
        )
        the_bell = PlotCell(
            "The bell",
            [PlotNode("e3", None), PlotNode("e4", None)],
            [PlotEdge("x2", "e3", "e4")],
            "",
            False,
            "p2",
        )
        self.document = Document.from_cells([the_door, the_bell])

    @parameterized.expand(
        [
            ("in_the_first_plot", PlotNode("e1", None), "The door"),
            ("in_the_second_plot", PlotNode("e4", None), "The bell"),
        ]
    )
    def test_belong_to_the_plot_that_has_them(self, _, node: PlotNode, expected_title: str) -> None:
        plot = get_plot_of_node(self.document, node)

        self.assertEqual(plot.title, expected_title)


class PlotEdgesOfAnEvent(unittest.TestCase):
    def setUp(self) -> None:
        # e1 leads to e2 and to e3, and e2 leads to e3.
        self.plot = PlotCell(
            "The door",
            [PlotNode("e1", None), PlotNode("e2", None), PlotNode("e3", None)],
            [PlotEdge("x1", "e1", "e2"), PlotEdge("x2", "e1", "e3"), PlotEdge("x3", "e2", "e3")],
            "",
            False,
            "p1",
        )

    @parameterized.expand(
        [
            ("none_lead_to_the_first_event", PlotNode("e1", None), []),
            ("one_leads_to_an_event", PlotNode("e2", None), [PlotEdge("x1", "e1", "e2")]),
            (
                "two_lead_to_an_event",
                PlotNode("e3", None),
                [PlotEdge("x2", "e1", "e3"), PlotEdge("x3", "e2", "e3")],
            ),
        ]
    )
    def test_inbound_are_the_edges_that_lead_to_the_event(
        self, _, node: PlotNode, expected: list[PlotEdge]
    ) -> None:
        inbound = self.plot.inbound_edges(node)

        self.assertEqual(inbound, expected)

    @parameterized.expand(
        [
            (
                "two_leave_an_event",
                PlotNode("e1", None),
                [PlotEdge("x1", "e1", "e2"), PlotEdge("x2", "e1", "e3")],
            ),
            ("one_leaves_an_event", PlotNode("e2", None), [PlotEdge("x3", "e2", "e3")]),
            ("none_leave_the_last_event", PlotNode("e3", None), []),
        ]
    )
    def test_outbound_are_the_edges_that_leave_the_event(
        self, _, node: PlotNode, expected: list[PlotEdge]
    ) -> None:
        outbound = self.plot.outbound_edges(node)

        self.assertEqual(outbound, expected)
