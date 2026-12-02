from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


TITLE_PAGE = "title-page"


@dataclass(frozen=True)
class TitlePageCell(cell.Cell):
    kind: str = field(default=TITLE_PAGE, init=False)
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
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> TitlePageCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> TitlePageCell:
        return replace(self, folded=folded)
