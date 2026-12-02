from __future__ import annotations

from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


MARKDOWN = "markdown"


class MarkdownCell(cell.Cell):
    def __init__(
        self,
        markdown_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._markdown_text = markdown_text
        self._folded = folded

    @property
    def markdown_text(self) -> str:
        return self._markdown_text

    def set_markdown_text(self, markdown_text: str) -> None:
        self._markdown_text = markdown_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def clone(self) -> MarkdownCell:
        cloned_cell = MarkdownCell(self._markdown_text, self._folded, self.unique_id)
        return cloned_cell

    def serialize(self) -> str:
        text = parser.serialize_cell(
            MARKDOWN, self.unique_id, {}, self._folded, self.markdown_text
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> MarkdownCell:
        markdown_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        markdown = cls(markdown_text, folded, unique_id)
        return markdown
