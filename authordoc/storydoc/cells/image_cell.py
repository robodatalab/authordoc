from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


IMAGE = "image"

_SRC = "src"
_FULL_PAGE = "full-page"
_NO = "no"


@dataclass(frozen=True)
class ImageCell(cell.Cell):
    src: str = ""
    full_page: bool = True
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> ImageCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> ImageCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        full_page = "" if self.full_page else _NO
        all_attributes = {_SRC: self.src, _FULL_PAGE: full_page}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            IMAGE, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> ImageCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        src = attributes.get(_SRC, "")
        full_page = attributes.get(_FULL_PAGE) != _NO
        image = cls(src, full_page, source, folded, unique_id)
        return image
