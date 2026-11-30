from __future__ import annotations

from dataclasses import dataclass

from authordoc.diff import AuthorDocDiff
from authordoc.parser import serialize

@dataclass(frozen=True)
class Suggestion:
    cell_id: str
    _diff: AuthorDocDiff

    def diff(self) -> AuthorDocDiff:
        return self._diff

    def with_the_diff(self, diff: AuthorDocDiff) -> Suggestion:
        suggestion = Suggestion(self.cell_id, diff)
        return suggestion

    def __str__(self) -> str:
        text = serialize([], [self])
        return text
