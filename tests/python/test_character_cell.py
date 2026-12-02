import unittest
from collections.abc import Callable

from parameterized import parameterized

from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.character_cell import CharacterCell
from authordoc.storydoc.cells.salient_concept_cell import SalientConceptCell


class CharacterConcepts(unittest.TestCase):
    THE_STORY = (
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->\n'
        "\n"
        '<!-- cell: salient-concept id="k2" title="The promise" -->\n'
        "\n"
        '<!-- cell: character id="v1" title="Captain Varn" concepts="k2, v1, x9, k1" -->\n'
        "\n"
        "She left the fleet.\n"
    )

    def test_are_the_concepts_the_character_supports_in_its_order_leaving_out_what_is_no_concept(self) -> None:
        document = Document.deserialize(self.THE_STORY)
        varn = document.cell_with_id("v1")
        assert isinstance(varn, CharacterCell)

        concepts = varn.concepts(document)

        motherhood, promise = SalientConceptsIterator(document)
        self.assertEqual(concepts, [promise, motherhood])

    @parameterized.expand(
        [
            ("its_backstory_is_rewritten", lambda character: character.with_source("She came back.")),
            ("it_is_folded", lambda character: character.with_folded(True)),
        ]
    )
    def test_are_kept_when(self, _, change: Callable[[CharacterCell], CharacterCell]) -> None:
        character = CharacterCell("Captain Varn", "", False, "v1", ["k1", "k2"])

        changed = change(character)

        self.assertEqual(changed.concept_ids, ("k1", "k2"))

    def test_are_written_into_the_characters_marker(self) -> None:
        motherhood = SalientConceptCell("Motherhood", [], "", False, "k1")
        character = CharacterCell("Captain Varn", "She left the fleet.", False, "v1")

        supporting = character.with_concepts([motherhood])

        written = Document.from_cells([supporting]).text
        self.assertEqual(
            written,
            '<!-- cell: character id="v1" title="Captain Varn" concepts="k1" -->\n'
            "\n"
            "She left the fleet.\n",
        )
