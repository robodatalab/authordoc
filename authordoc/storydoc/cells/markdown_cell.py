from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


MARKDOWN = "markdown"


@dataclass(frozen=True)
class MarkdownCell(cell.Cell):
    kind: str = field(default=MARKDOWN, init=False)
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> MarkdownCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> MarkdownCell:
        return replace(self, folded=folded)
