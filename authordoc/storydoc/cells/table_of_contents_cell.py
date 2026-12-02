from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


TABLE_OF_CONTENTS = "contents"


@dataclass(frozen=True)
class TableOfContentsCell(cell.Cell):
    kind: str = field(default=TABLE_OF_CONTENTS, init=False)
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> TableOfContentsCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> TableOfContentsCell:
        return replace(self, folded=folded)
