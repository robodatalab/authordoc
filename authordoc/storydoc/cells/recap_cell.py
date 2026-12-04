from __future__ import annotations

from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


RECAP = "recap"

_DOCUMENTS = "documents"


@cell_registry.register(RECAP)
class RecapCell(cell.Cell):
    def __init__(
        self,
        documents: str = "",
        recap_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._documents = documents
        self._recap_text = recap_text
        self._folded = folded

    @property
    def documents(self) -> str:
        return self._documents

    @property
    def recap_text(self) -> str:
        return self._recap_text

    def set_recap_text(self, recap_text: str) -> None:
        self._recap_text = recap_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        all_attributes = {_DOCUMENTS: self.documents}
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            RECAP, self.unique_id, attributes, self._folded, self.recap_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        if kind != RECAP:
            raise ValueError(f'No "{RECAP}" cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        recap_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        documents = attributes.get(_DOCUMENTS, "")
        recap = cls(documents, recap_text, folded, unique_id)
        return recap
