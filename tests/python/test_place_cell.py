import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.place_cell import PlaceCell


class PlaceParent(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: character id="v1" title="Varn" -->\n'
    )

    @parameterized.expand(
        [
            ("the_place_of_its_id", "en", "en"),
            ("none_when_no_cell_has_its_id", "x9", None),
            ("none_when_the_cell_of_its_id_is_not_a_place", "v1", None),
            ("none_when_it_names_none", "", None),
        ]
    )
    def test_is(self, _, parent_id: str, expected: str | None) -> None:
        document = Document.deserialize(self.THE_STORY)
        place = PlaceCell("The lane", "", False, "l1", parent_id)

        parent = place.parent(document)

        self.assertEqual(None if parent is None else parent.unique_id, expected)

    @parameterized.expand(
        [
            ("the_place_given", PlaceCell("England", "", False, "en"), "en"),
            ("none_given_none", None, ""),
        ]
    )
    def test_is_replaced_by(self, _, parent: PlaceCell | None, expected: str) -> None:
        place = PlaceCell("Hollowmere village", "", False, "hv", "x9")

        placed = place.with_parent(parent)

        self.assertEqual(placed.parent_id, expected)

    @parameterized.expand(
        [
            ("its_description_is_rewritten", lambda place: place.with_source("A village of weavers.")),
            ("it_is_folded", lambda place: place.with_folded(True)),
        ]
    )
    def test_is_kept_when(self, _, change: Callable[[PlaceCell], PlaceCell]) -> None:
        place = PlaceCell("Hollowmere village", "", False, "hv", "en")

        changed = change(place)

        self.assertEqual(changed.parent_id, "en")

    def test_is_written_into_the_places_marker(self) -> None:
        england = PlaceCell("England", "", False, "en")
        village = PlaceCell("Hollowmere village", "A village of weavers.", False, "hv")

        placed = village.with_parent(england)

        written = Document.from_cells([placed]).text
        self.assertEqual(
            written,
            '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
            "\n"
            "A village of weavers.\n",
        )


class PlaceAncestors(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("every_place_up_to_the_outermost_the_nearest_first", "hv", ["hv", "en"]),
            ("none_for_the_outermost", "", []),
            ("none_when_its_parent_is_gone", "x9", []),
            ("none_when_the_places_it_lies_within_lie_within_one_another_in_a_circle", "a", []),
        ]
    )
    def test_are(self, _, parent_id: str, expected: list[str]) -> None:
        document = Document.deserialize(self.THE_STORY)
        place = PlaceCell("The lane", "", False, "ln", parent_id)

        ancestors = place.ancestors(document)

        self.assertEqual([ancestor.unique_id for ancestor in ancestors], expected)


class PlaceChildren(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->\n'
        "\n"
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("the_places_whose_parent_it_is_in_the_order_of_the_story", "en", ["hv", "hg"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are(self, _, place_id: str, expected: list[str]) -> None:
        document = Document.deserialize(self.THE_STORY)
        place = PlaceCell("", "", False, place_id)

        children = place.children(document)

        self.assertEqual([child.unique_id for child in children], expected)
