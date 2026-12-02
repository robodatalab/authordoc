from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


CHAPTER = "chapter"

_TITLE = "title"


@dataclass(frozen=True)
class ChapterCell(cell.Cell):
    title: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> ChapterCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> ChapterCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {_TITLE: self.title}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            CHAPTER, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> ChapterCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        chapter = cls(title, source, folded, unique_id)
        return chapter
