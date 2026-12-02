import unittest

from parameterized import parameterized

from authordoc.iterators.breadth_first_places_iterator import BreadthFirstPlacesIterator
from authordoc.iterators.depth_first_places_iterator import DepthFirstPlacesIterator
from authordoc.iterators.top_level_places_iterator import TopLevelPlacesIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.place_cell import PlaceCell


class DocumentPlaces(unittest.TestCase):
    @parameterized.expand(
        [
            (
                "the_places_that_lie_within_no_other_in_the_order_of_the_story",
                '<!-- cell: place id="en" title="England" -->\n'
                "\n"
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
                "\n"
                '<!-- cell: place id="ws" title="Westmarch" -->\n',
                ["en", "ws"],
            ),
            (
                "the_places_whose_parent_is_gone_or_that_lie_within_one_another_in_a_circle",
                '<!-- cell: place id="o" title="Orbit" parent="x9" -->\n'
                "\n"
                '<!-- cell: place id="a" title="A" parent="b" -->\n'
                "\n"
                '<!-- cell: place id="b" title="B" parent="a" -->\n',
                ["o", "a", "b"],
            ),
        ]
    )
    def test_are(self, _, written: str, expected: list[str]) -> None:
        document = Document.deserialize(written)

        places = TopLevelPlacesIterator(document)

        self.assertEqual([place.unique_id for place in places], expected)


class NestedPlaces(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: place id="en" title="England" -->\n'
        "\n"
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->\n'
        "\n"
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->\n'
        "\n"
        '<!-- cell: place id="mk" title="The market" parent="hg" -->\n'
        "\n"
        '<!-- cell: place id="a" title="A" parent="b" -->\n'
        "\n"
        '<!-- cell: place id="b" title="B" parent="a" -->\n'
    )

    @parameterized.expand(
        [
            ("every_one_breadth_first", "en", ["hv", "hg", "ln", "mk"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are_walked_breadth_first(self, _, place_id: str, expected: list[str]) -> None:
        document = Document.deserialize(self.THE_STORY)
        place = PlaceCell("", "", False, place_id)

        places_breadth_first = BreadthFirstPlacesIterator(document, place)

        self.assertEqual([nested.unique_id for nested in places_breadth_first], expected)

    @parameterized.expand(
        [
            ("every_one_depth_first", "en", ["hv", "ln", "hg", "mk"]),
            ("none_for_a_place_with_none_within_it", "ln", []),
            ("none_for_a_place_that_lies_within_another_in_a_circle", "a", []),
        ]
    )
    def test_are_walked_depth_first(self, _, place_id: str, expected: list[str]) -> None:
        document = Document.deserialize(self.THE_STORY)
        place = PlaceCell("", "", False, place_id)

        places_depth_first = DepthFirstPlacesIterator(document, place)

        self.assertEqual([nested.unique_id for nested in places_depth_first], expected)
