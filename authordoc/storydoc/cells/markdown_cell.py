from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


MARKDOWN = "markdown"


@dataclass(frozen=True)
class MarkdownCell(cell.Cell):
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> MarkdownCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> MarkdownCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        text = parser.serialize_cell(
            MARKDOWN, self.unique_id, {}, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> MarkdownCell:
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        markdown = cls(source, folded, unique_id)
        return markdown
