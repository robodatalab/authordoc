import unittest
from unittest.mock import patch
from uuid import UUID

from authordoc.iterators.salient_concepts_iterator import SalientConceptsIterator
from authordoc.storydoc.storydoc import Document
from authordoc.storydoc.cells.salient_concept_cell import (
    SalientConceptCell,
    SalientConceptReference,
)
from authordoc.storydoc.cells.story_word_range import StoryWordRange


class SalientConcepts(unittest.TestCase):
    @patch("authordoc.storydoc.cells.salient_concept_cell.uuid4", return_value=UUID("3f1c0e2a-0000-4000-8000-000000000001"))
    def test_a_reference_written_without_an_id_is_given_one(self, _uuid4) -> None:
        document = Document.deserialize(
            '<!-- cell: markdown id="m1" -->\n'
            '\n'
            'She saw the door.\n'
            '\n'
            '<!-- cell: salient-concept id="k1" title="Door" words="m1:8-17" -->\n'
        )

        salient_concepts_iterator = SalientConceptsIterator(document)

        salient_concepts = list(salient_concepts_iterator)

        self.assertEqual(
            salient_concepts,
            [
                SalientConceptCell("Door", [
                        SalientConceptReference("3f1c0e2a-0000-4000-8000-000000000001", StoryWordRange("m1", 8, 17)),
                    ], "", False, "k1")
            ],
        )

    def test_are_written_with_the_ids_of_their_references(self) -> None:
        written = Document.from_cells([
            SalientConceptCell("Door", [
                    SalientConceptReference("r1", StoryWordRange("m1", 8, 17)),
                    SalientConceptReference("r2", StoryWordRange("m1", 0, 7)),
                ], "", False, "k1")
        ]).text

        self.assertEqual(written, '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n')

    def test_take_new_references_in_place_of_the_ones_they_had(self) -> None:
        old_range = StoryWordRange("m1", 8, 17)
        old_reference = SalientConceptReference("r1", old_range)
        new_range = StoryWordRange("m1", 0, 7)
        new_reference = SalientConceptReference("r2", new_range)
        salient_concept = SalientConceptCell("Door", [old_reference], "", False, "k1")

        salient_concept.set_references([new_reference])

        self.assertEqual(salient_concept.references, (new_reference,))
