from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Self
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cell_registry
from authordoc.storydoc import parser


@cell_registry.register(cell_registry.ANY_KIND)
class UnknownCell(cell.Cell):
    def __init__(
        self,
        kind: str,
        attrs: Mapping[str, str] = MappingProxyType({}),
        body_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._kind = kind
        self._attrs = dict(attrs)
        self._body_text = body_text
        self._folded = folded

    @property
    def kind(self) -> str:
        return self._kind

    @property
    def attrs(self) -> Mapping[str, str]:
        read_only_attrs = MappingProxyType(self._attrs)
        return read_only_attrs

    @property
    def body_text(self) -> str:
        return self._body_text

    def set_body_text(self, body_text: str) -> None:
        self._body_text = body_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def _serialize_impl(self) -> str:
        attributes = dict(self.attrs)
        text = parser.serialize_cell(
            self.kind, self.unique_id, attributes, self._folded, self.body_text
        )
        return text

    @classmethod
    def _deserialize_impl(cls, text: str) -> Self:
        kind = parser.deserialize_kind(text)
        registered_cell_type = cell_registry.registered_cell_type(kind)
        if registered_cell_type is not cls:
            raise ValueError(f'No unknown cell is written as "{kind}"')
        attributes = parser.deserialize_attributes(text)
        body_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        unknown = cls(kind, attributes, body_text, folded, unique_id)
        return unknown
