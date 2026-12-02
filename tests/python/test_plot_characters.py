import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.iterators.plots_iterator import PlotsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.character_cell import CharacterCell
from authordoc.storydoc.cells.plot_cell import PlotCell, PlotNode


class PlotCharacters(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: character id="v1" title="Captain Varn" -->\n'
        "\n"
        '<!-- cell: character id="d1" title="Lia" -->\n'
        "\n"
        '<!-- cell: place id="h1" title="Varn\'s house" -->\n'
        "\n"
        '<!-- cell: plot id="p1" title="Captain Varn and her daughter" characters="d1, h1, x9, v1" -->\n'
        "\n"
        '<ol title="How Captain Varn gave her life to buy her daughter time.">\n'
        "</ol>\n"
    )

    def test_are_the_characters_the_plot_follows_in_its_order_leaving_out_what_is_no_character(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        (plot,) = PlotsIterator(document)

        characters = plot.characters(document)

        varn = document.cell_with_id("v1")
        lia = document.cell_with_id("d1")
        self.assertEqual(characters, [lia, varn])

    @parameterized.expand(
        [
            ("its_overview_is_rewritten", lambda plot: plot.with_overview("A mother.")),
            ("its_events_change", lambda plot: plot.with_nodes([PlotNode("e1", None)])),
            ("its_concepts_change", lambda plot: plot.with_concepts([])),
            ("it_is_folded", lambda plot: plot.with_folded(True)),
        ]
    )
    def test_are_kept_when(self, _, change: Callable[[PlotCell], PlotCell]) -> None:
        plot = PlotCell("The door", [], [], "", False, "p1", [], ["v1", "d1"])

        changed = change(plot)

        self.assertEqual(changed.character_ids, ("v1", "d1"))

    def test_are_written_into_the_plots_marker(self) -> None:
        varn = CharacterCell("Captain Varn", "", False, "v1")
        lia = CharacterCell("Lia", "", False, "d1")
        plot = PlotCell("The door", [], [], "She finds the door.", False, "p1")

        following = plot.with_characters([varn, lia])

        written = Document.from_cells([following]).text
        self.assertEqual(
            written,
            '<!-- cell: plot id="p1" title="The door" characters="v1, d1" -->\n'
            "\n"
            '<ol title="She finds the door.">\n'
            "</ol>\n",
        )
