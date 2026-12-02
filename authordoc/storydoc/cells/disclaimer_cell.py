from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


DISCLAIMER = "disclaimer"

_TITLE = "title"


@dataclass(frozen=True)
class DisclaimerCell(cell.Cell):
    title: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> DisclaimerCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> DisclaimerCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {_TITLE: self.title}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            DISCLAIMER, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> DisclaimerCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        disclaimer = cls(title, source, folded, unique_id)
        return disclaimer
