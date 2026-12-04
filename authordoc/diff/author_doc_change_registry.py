from __future__ import annotations

from typing import TypeVar

from authordoc.diff import author_doc_change

_AuthorDocChangeType = TypeVar("_AuthorDocChangeType", bound=type[author_doc_change.AuthorDocChange])

_registered_change_types: list[type[author_doc_change.AuthorDocChange]] = []


def register(change_type: _AuthorDocChangeType) -> _AuthorDocChangeType:
    _registered_change_types.append(change_type)
    return change_type


def registered_change_types() -> list[type[author_doc_change.AuthorDocChange]]:
    change_types = list(_registered_change_types)
    return change_types
