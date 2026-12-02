from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

_NON_WHITESPACE_RUN = re.compile(r"\S+")
_WORD_CHARACTER = re.compile(r"\w", re.ASCII)


@dataclass(frozen=True)
class TextWord:
    text: str
    start_character_offset: int
    end_character_offset: int


class TextWordsIterator:
    def __init__(self, text: str) -> None:
        self._text = text

    def __iter__(self) -> Iterator[TextWord]:
        for match in _NON_WHITESPACE_RUN.finditer(self._text):
            if _WORD_CHARACTER.search(match.group()):
                yield TextWord(match.group(), match.start(), match.end())
