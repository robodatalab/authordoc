from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


DIVIDER = "divider"


@cell_registry.register(DIVIDER)
class DividerCell(cell.Cell):
    def __init__(
        self,
        divider_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._divider_text = divider_text
        self._folded = folded

    @property
    def divider_text(self) -> str:
        return self._divider_text

    def set_divider_text(self, divider_text: str) -> None:
        self._divider_text = divider_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        text = parser.serialize_cell(
            DIVIDER, self.unique_id, {}, self._folded, self.divider_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != DIVIDER:
            raise ValueError(f'No "{DIVIDER}" cell is written as "{kind}"')
        divider_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        divider = cls(divider_text, folded, unique_id)
        return divider
