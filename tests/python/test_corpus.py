import json
import unittest
from pathlib import Path

from authordoc.diff import AuthorDocDiff
from authordoc.storydoc import parser
from authordoc.storydoc.storydoc import Document


CORPUS = json.loads(
    (Path(__file__).parents[1] / "storydoc_corpus.json").read_text(encoding="utf-8")
)


class Corpus(unittest.TestCase):
    def test_every_document_reads_as_the_corpus_says(self) -> None:
        # The same file drives the TypeScript tests, so a rule added in one
        # language cannot quietly go unimplemented in the other.
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                expected = [(c["kind"], c["source"], c["id"]) for c in case["cells"]]
                document = Document.deserialize(case["text"])
                parsed = []
                for cell in document.cells:
                    cell_text = cell.serialize()
                    kind = parser.deserialize_kind(cell_text)
                    source = parser.deserialize_source(cell_text)
                    parsed.append((kind, source, cell.unique_id))
                self.assertEqual(parsed, expected)

    def test_every_document_reads_the_suggestions_the_corpus_says(self) -> None:
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                expected = [(s["id"], s["changes"]) for s in case["suggestions"]]
                document = Document.deserialize(case["text"])
                parsed = [
                    (suggestion.cell_id, [type(change).__name__ for change in AuthorDocDiff.from_suggestion(suggestion).changes])
                    for suggestion in document.suggestions
                ]
                self.assertEqual(parsed, expected)

    def test_every_document_is_written_back_byte_for_byte(self) -> None:
        # Round-tripping through this library alone would let the two
        # implementations drift apart while both stayed self-consistent, so the
        # corpus pins the bytes rather than the behaviour.
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                written = Document.deserialize(case["text"]).serialize()
                self.assertEqual(written, case["dumped"])

    def test_every_document_survives_a_round_trip(self) -> None:
        for case in CORPUS["cases"]:
            with self.subTest(case=case["name"]):
                document = Document.deserialize(case["text"])
                cells = document.cells
                self.assertEqual(Document.from_cells(cells).cells, cells)
