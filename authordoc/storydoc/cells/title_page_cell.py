from __future__ import annotations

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


class TitlePageCell(cell.Cell):
    def __init__(
        self,
        title: str = "",
        subtitle: str = "",
        author: str = "",
        publisher: str = "",
        date: str = "",
        version: str = "",
        isbn: str = "",
        cover_designer: str = "",
        language: str = "",
        title_page_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._title = title
        self._subtitle = subtitle
        self._author = author
        self._publisher = publisher
        self._date = date
        self._version = version
        self._isbn = isbn
        self._cover_designer = cover_designer
        self._language = language
        self._title_page_text = title_page_text
        self._folded = folded

    @property
    def title(self) -> str:
        return self._title

    @property
    def subtitle(self) -> str:
        return self._subtitle

    @property
    def author(self) -> str:
        return self._author

    @property
    def publisher(self) -> str:
        return self._publisher

    @property
    def date(self) -> str:
        return self._date

    @property
    def version(self) -> str:
        return self._version

    @property
    def isbn(self) -> str:
        return self._isbn

    @property
    def cover_designer(self) -> str:
        return self._cover_designer

    @property
    def language(self) -> str:
        return self._language

    @property
    def title_page_text(self) -> str:
        return self._title_page_text

    def set_title_page_text(self, title_page_text: str) -> None:
        self._title_page_text = title_page_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def clone(self) -> TitlePageCell:
        cloned_cell = TitlePageCell(
            self._title,
            self._subtitle,
            self._author,
            self._publisher,
            self._date,
            self._version,
            self._isbn,
            self._cover_designer,
            self._language,
            self._title_page_text,
            self._folded,
            self.unique_id,
        )
        return cloned_cell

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
            TITLE_PAGE, self.unique_id, attributes, self._folded, self.title_page_text
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> TitlePageCell:
        attributes = parser.deserialize_attributes(text)
        title_page_text = parser.deserialize_source(text)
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
            title_page_text,
            folded,
            unique_id,
        )
        return title_page
