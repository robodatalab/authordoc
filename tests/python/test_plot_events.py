import unittest

from parameterized import parameterized

from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.character_cell import CharacterCell
from authordoc.storydoc.cells.place_cell import PlaceCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotEdge, PlotNode
from authordoc.storydoc.cells.story_word_range import StoryWordRange


THE_PLOT = PlotCell("The bell", [PlotNode("n-bell", StoryWordRange("c3", 0, 18))], [], "", False, "p1")


class PlotEvents(unittest.TestCase):
    THE_PLOT = (
        '<!-- cell: plot id="p2" title="Captain Varn and her daughter" edges="x1:e1>e2" -->\n'
        '\n'
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        '<li id="e1" timestamp="1.1" place="h1" characters="v1, d1" words="m1:412-468">'
        'Captain Varn watches the news with her daughter.</li>\n'
        '<li id="e2" timestamp="1.4" place="c1" characters="v1">'
        'Varn is given command of the corvette.</li>\n'
        '</ol>\n'
    )

    def test_are_read_with_their_timestamp_place_characters_words_and_summary(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        self.assertEqual(
            plot,
            PlotCell(
                "Captain Varn and her daughter",
                [
                    PlotNode(
                        "e1",
                        StoryWordRange("m1", 412, 468),
                        "1.1",
                        "h1",
                        ["v1", "d1"],
                        "Captain Varn watches the news with her daughter.",
                    ),
                    PlotNode(
                        "e2",
                        None,
                        "1.4",
                        "c1",
                        ["v1"],
                        "Varn is given command of the corvette.",
                    ),
                ],
                [PlotEdge("x1", "e1", "e2")],
                "How Captain Varn gave her life to buy her daughter time.",
                False,
                "p2",
            ),
        )

    def test_are_written_in_the_order_the_plot_gives_them(self) -> None:
        plot = PlotCell(
            "The door",
            [
                PlotNode("e2", None, "1.2", "h2", [], "She opens the door."),
                PlotNode("e1", StoryWordRange("m1", 8, 17), "1.1", "h2", ["v1"], "She finds the door."),
            ],
            [PlotEdge("x1", "e1", "e2")],
            "She finds a door, and opens it.",
            False,
            "p1",
        )

        written = Document.from_cells([plot]).text

        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" edges="x1:e1>e2" -->\n'
            '\n'
            '<ol title="She finds a door, and opens it.">\n'
            '<li id="e2" timestamp="1.2" place="h2">She opens the door.</li>\n'
            '<li id="e1" timestamp="1.1" place="h2" characters="v1" words="m1:8-17">She finds the door.</li>\n'
            '</ol>\n',
        )

    def test_are_kept_when_the_overview_is_rewritten(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        redescribed = plot.with_overview("How a mother bought her daughter time.")

        self.assertEqual(redescribed.overview, "How a mother bought her daughter time.")
        self.assertEqual(redescribed.nodes, plot.nodes)

    def test_are_read_again_from_the_body_when_the_body_is_rewritten(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        rewritten = plot.with_source(
            '<ol title="A mother.">\n'
            '<li id="e1" timestamp="2.1" place="o1">Varn calls her daughter.</li>\n'
            '</ol>'
        )

        self.assertEqual(rewritten.overview, "A mother.")
        self.assertEqual(
            rewritten.nodes, (PlotNode("e1", None, "2.1", "o1", [], "Varn calls her daughter."),)
        )
        self.assertEqual(rewritten.edges, plot.edges)

    def test_are_found_by_their_id(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        found = plot.get_node_by_id("e2")

        self.assertEqual(found, plot.nodes[1])

    def test_an_id_no_event_has_is_not_found(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)

        with self.assertRaises(KeyError):
            plot.get_node_by_id("e3")

    def test_take_a_new_moment_place_characters_summary_and_words_one_at_a_time(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        event, _ = plot.nodes

        timed = event.with_timestamp("2.1")
        moved = timed.with_place(PlaceCell("Orbit", "", False, "o1"))
        recast = moved.with_characters([CharacterCell("Lia", "", False, "d1")])
        retold = recast.with_summary("Varn calls her daughter.")
        untold = retold.with_story_word_range(None)

        self.assertEqual(untold, PlotNode("e1", None, "2.1", "o1", ["d1"], "Varn calls her daughter."))
        self.assertEqual(event.summary, "Captain Varn watches the news with her daughter.")

    def test_happen_in_no_place_once_given_none(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        event, _ = plot.nodes

        nowhere = event.with_place(None)

        self.assertEqual(nowhere.place_id, "")

    @parameterized.expand(
        [
            ("the_place_of_its_id", "h1", PlaceCell("Varn's house", "", False, "h1")),
            ("none_when_no_cell_has_its_id", "h9", None),
            ("none_when_the_cell_of_its_id_is_not_a_place", "v1", None),
        ]
    )
    def test_find_in_the_document(self, _, place_id: str, expected: PlaceCell | None) -> None:
        document = Document.from_cells(
            [
                PlaceCell("Varn's house", "", False, "h1"),
                CharacterCell("Captain Varn", "", False, "v1"),
            ]
        )
        event = PlotNode("e1", None, "1.1", place_id, [], "")

        place = event.place(document)

        self.assertEqual(place, expected)

    @parameterized.expand(
        [
            (
                "the_characters_of_their_ids_in_the_events_order",
                ["d1", "v1"],
                [
                    CharacterCell("Lia", "", False, "d1"),
                    CharacterCell("Captain Varn", "", False, "v1"),
                ],
            ),
            ("no_character_when_no_cell_has_its_id", ["v9"], []),
            ("no_character_when_the_cell_of_its_id_is_not_a_character", ["h1"], []),
            ("no_characters_when_the_event_references_none", [], []),
        ]
    )
    def test_find_their_characters_in_the_document(
        self, _, character_ids: list[str], expected: list[CharacterCell]
    ) -> None:
        document = Document.from_cells(
            [
                PlaceCell("Varn's house", "", False, "h1"),
                CharacterCell("Captain Varn", "", False, "v1"),
                CharacterCell("Lia", "", False, "d1"),
            ]
        )
        event = PlotNode("e1", None, "1.1", "", character_ids, "")

        characters = event.characters(document)

        self.assertEqual(characters, expected)

    def test_one_is_put_in_place_of_the_event_of_its_id(self) -> None:
        document = Document.deserialize(self.THE_PLOT)
        (plot,) = PlotsIterator(document)
        first, second = plot.nodes
        retold = second.with_summary("Varn takes command of the corvette.")

        replotted = plot.with_node(retold)

        self.assertEqual(replotted.nodes, (first, retold))
        self.assertEqual(replotted.edges, plot.edges)
        self.assertEqual(plot.nodes, (first, second))
