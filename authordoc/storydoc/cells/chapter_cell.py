from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


CHAPTER = "chapter"

_TITLE = "title"


@cell_registry.register(CHAPTER)
class ChapterCell(cell.Cell):
    def __init__(
        self,
        title: str = "",
        chapter_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._title = title
        self._chapter_text = chapter_text
        self._folded = folded

    @property
    def title(self) -> str:
        return self._title

    @property
    def chapter_text(self) -> str:
        return self._chapter_text

    def set_chapter_text(self, chapter_text: str) -> None:
        self._chapter_text = chapter_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        all_attributes = {_TITLE: self.title}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            CHAPTER, self.unique_id, attributes, self._folded, self.chapter_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != CHAPTER:
            raise ValueError(f'No "{CHAPTER}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        chapter_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        chapter = cls(title, chapter_text, folded, unique_id)
        return chapter
