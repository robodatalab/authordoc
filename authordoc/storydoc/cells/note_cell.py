from __future__ import annotations

from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell


NOTE = "note"


@dataclass(frozen=True)
class NoteCell(cell.Cell):
    kind: str = field(default=NOTE, init=False)
    source: str = ""
    folded: bool = False
    at: tuple[int, int] | None = field(default=None, compare=False)
    _unique_id: str = field(default_factory=lambda: str(uuid4()))

    def with_source(self, source: str) -> NoteCell:
        return replace(self, source=source)

    def with_folded(self, folded: bool) -> NoteCell:
        return replace(self, folded=folded)
