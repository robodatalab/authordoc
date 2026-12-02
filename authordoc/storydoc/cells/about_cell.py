from __future__ import annotations

from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


ABOUT = "about"

_KDP = "kdp"
_WEBSITE = "website"
_SUBSTACK = "substack"
_PORTRAIT = "portrait"


class AboutCell(cell.Cell):
    def __init__(
        self,
        kdp: str = "",
        website: str = "",
        substack: str = "",
        portrait: str = "",
        authors_bio: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._kdp = kdp
        self._website = website
        self._substack = substack
        self._portrait = portrait
        self._authors_bio = authors_bio
        self._folded = folded

    @property
    def kdp(self) -> str:
        return self._kdp

    @property
    def website(self) -> str:
        return self._website

    @property
    def substack(self) -> str:
        return self._substack

    @property
    def portrait(self) -> str:
        return self._portrait

    @property
    def authors_bio(self) -> str:
        return self._authors_bio

    def set_authors_bio(self, authors_bio: str) -> None:
        self._authors_bio = authors_bio

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def clone(self) -> AboutCell:
        cloned_cell = AboutCell(
            self._kdp,
            self._website,
            self._substack,
            self._portrait,
            self._authors_bio,
            self._folded,
            self.unique_id,
        )
        return cloned_cell

    def serialize(self) -> str:
        all_attributes = {
            _KDP: self.kdp,
            _WEBSITE: self.website,
            _SUBSTACK: self.substack,
            _PORTRAIT: self.portrait,
        }
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            ABOUT, self.unique_id, attributes, self._folded, self.authors_bio
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> AboutCell:
        attributes = parser.deserialize_attributes(text)
        authors_bio = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        kdp = attributes.get(_KDP, "")
        website = attributes.get(_WEBSITE, "")
        substack = attributes.get(_SUBSTACK, "")
        portrait = attributes.get(_PORTRAIT, "")
        about = cls(kdp, website, substack, portrait, authors_bio, folded, unique_id)
        return about
