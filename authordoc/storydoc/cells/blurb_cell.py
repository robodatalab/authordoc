from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


BLURB = "blurb"


@cell_registry.register(BLURB)
class BlurbCell(cell.Cell):
    def __init__(
        self,
        blurb_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._blurb_text = blurb_text
        self._folded = folded

    @property
    def blurb_text(self) -> str:
        return self._blurb_text

    def set_blurb_text(self, blurb_text: str) -> None:
        self._blurb_text = blurb_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        text = parser.serialize_cell(
            BLURB, self.unique_id, {}, self._folded, self.blurb_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != BLURB:
            raise ValueError(f'No "{BLURB}" cell is written as "{kind}"')
        blurb_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        blurb = cls(blurb_text, folded, unique_id)
        return blurb
