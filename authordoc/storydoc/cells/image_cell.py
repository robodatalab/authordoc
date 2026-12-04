from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


IMAGE = "image"

_SRC = "src"
_FULL_PAGE = "full-page"
_NO = "no"


@cell_registry.register(IMAGE)
class ImageCell(cell.Cell):
    def __init__(
        self,
        src: str = "",
        full_page: bool = True,
        image_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._src = src
        self._full_page = full_page
        self._image_text = image_text
        self._folded = folded

    @property
    def src(self) -> str:
        return self._src

    @property
    def full_page(self) -> bool:
        return self._full_page

    @property
    def image_text(self) -> str:
        return self._image_text

    def set_image_text(self, image_text: str) -> None:
        self._image_text = image_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        full_page = "" if self.full_page else _NO
        all_attributes = {_SRC: self.src, _FULL_PAGE: full_page}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            IMAGE, self.unique_id, attributes, self._folded, self.image_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != IMAGE:
            raise ValueError(f'No "{IMAGE}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        image_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        src = attributes.get(_SRC, "")
        full_page = attributes.get(_FULL_PAGE) != _NO
        image = cls(src, full_page, image_text, folded, unique_id)
        return image
