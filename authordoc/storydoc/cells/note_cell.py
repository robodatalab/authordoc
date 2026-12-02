from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


NOTE = "note"


@dataclass(frozen=True)
class NoteCell(cell.Cell):
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> NoteCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> NoteCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        text = parser.serialize_cell(
            NOTE, self.unique_id, {}, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> NoteCell:
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        note = cls(source, folded, unique_id)
        return note
