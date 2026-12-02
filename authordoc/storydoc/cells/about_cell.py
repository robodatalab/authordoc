from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


ABOUT = "about"

_KDP = "kdp"
_WEBSITE = "website"
_SUBSTACK = "substack"
_PORTRAIT = "portrait"


@dataclass(frozen=True)
class AboutCell(cell.Cell):
    kdp: str = ""
    website: str = ""
    substack: str = ""
    portrait: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> AboutCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> AboutCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {
            _KDP: self.kdp,
            _WEBSITE: self.website,
            _SUBSTACK: self.substack,
            _PORTRAIT: self.portrait,
        }
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            ABOUT, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> AboutCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        kdp = attributes.get(_KDP, "")
        website = attributes.get(_WEBSITE, "")
        substack = attributes.get(_SUBSTACK, "")
        portrait = attributes.get(_PORTRAIT, "")
        about = cls(kdp, website, substack, portrait, source, folded, unique_id)
        return about
