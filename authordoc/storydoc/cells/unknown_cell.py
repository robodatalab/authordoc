from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


@dataclass(frozen=True)
class UnknownCell(cell.Cell):
    kind: str
    attrs: Mapping[str, str] = field(default_factory=dict)
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        # Kept as a read-only view of a copy, whatever mapping they come as, so that
        # no one changes them in place.
        attrs = dict(self.attrs)
        read_only = MappingProxyType(attrs)
        object.__setattr__(self, "attrs", read_only)

    def with_source(self, source: str) -> UnknownCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> UnknownCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        attributes = dict(self.attrs)
        text = parser.serialize_cell(
            self.kind, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> UnknownCell:
        kind = parser.deserialize_kind(text)
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        unknown = cls(kind, attributes, source, folded, unique_id)
        return unknown
