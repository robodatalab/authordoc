from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


DIVIDER = "divider"


@dataclass(frozen=True)
class DividerCell(cell.Cell):
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> DividerCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> DividerCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        text = parser.serialize_cell(
            DIVIDER, self.unique_id, {}, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> DividerCell:
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        divider = cls(source, folded, unique_id)
        return divider
