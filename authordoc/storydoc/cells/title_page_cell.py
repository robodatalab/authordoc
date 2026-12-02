from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


TITLE_PAGE = "title-page"

_TITLE = "title"
_SUBTITLE = "subtitle"
_AUTHOR = "author"
_PUBLISHER = "publisher"
_DATE = "date"
_VERSION = "version"
_ISBN = "isbn"
_COVER_DESIGNER = "cover-designer"
_LANGUAGE = "language"


@dataclass(frozen=True)
class TitlePageCell(cell.Cell):
    title: str = ""
    subtitle: str = ""
    author: str = ""
    publisher: str = ""
    date: str = ""
    version: str = ""
    isbn: str = ""
    cover_designer: str = ""
    language: str = ""
    source: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> TitlePageCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> TitlePageCell:
        return replace(self, folded=folded)

    def serialize(self) -> str:
        all_attributes = {
            _TITLE: self.title,
            _SUBTITLE: self.subtitle,
            _AUTHOR: self.author,
            _PUBLISHER: self.publisher,
            _DATE: self.date,
            _VERSION: self.version,
            _ISBN: self.isbn,
            _COVER_DESIGNER: self.cover_designer,
            _LANGUAGE: self.language,
        }
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            TITLE_PAGE, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> TitlePageCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_TITLE, "")
        subtitle = attributes.get(_SUBTITLE, "")
        author = attributes.get(_AUTHOR, "")
        publisher = attributes.get(_PUBLISHER, "")
        date = attributes.get(_DATE, "")
        version = attributes.get(_VERSION, "")
        isbn = attributes.get(_ISBN, "")
        cover_designer = attributes.get(_COVER_DESIGNER, "")
        language = attributes.get(_LANGUAGE, "")
        title_page = cls(
            title,
            subtitle,
            author,
            publisher,
            date,
            version,
            isbn,
            cover_designer,
            language,
            source,
            folded,
            unique_id,
        )
        return title_page
