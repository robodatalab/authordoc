from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


RECAP = "recap"


@dataclass(frozen=True)
class RecapCell(cell.Cell):
    kind: str = field(default=RECAP, init=False)
    documents: str = ""
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> RecapCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> RecapCell:
        return replace(self, folded=folded)
