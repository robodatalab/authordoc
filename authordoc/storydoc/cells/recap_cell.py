from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


RECAP = "recap"

_DOCUMENTS = "documents"


@dataclass(frozen=True)
class RecapCell(cell.Cell):
    documents: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> RecapCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> RecapCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {_DOCUMENTS: self.documents}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            RECAP, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> RecapCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        documents = attributes.get(_DOCUMENTS, "")
        recap = cls(documents, source, folded, unique_id)
        return recap
