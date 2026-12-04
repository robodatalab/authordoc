from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


TABLE_OF_CONTENTS = "contents"


@cell_registry.register(TABLE_OF_CONTENTS)
class TableOfContentsCell(cell.Cell):
    def __init__(
        self,
        table_of_contents_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._table_of_contents_text = table_of_contents_text
        self._folded = folded

    @property
    def table_of_contents_text(self) -> str:
        return self._table_of_contents_text

    def set_table_of_contents_text(self, table_of_contents_text: str) -> None:
        self._table_of_contents_text = table_of_contents_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        text = parser.serialize_cell(
            TABLE_OF_CONTENTS, self.unique_id, {}, self._folded, self.table_of_contents_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != TABLE_OF_CONTENTS:
            raise ValueError(f'No "{TABLE_OF_CONTENTS}" cell is written as "{kind}"')
        table_of_contents_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        table_of_contents = cls(table_of_contents_text, folded, unique_id)
        return table_of_contents
