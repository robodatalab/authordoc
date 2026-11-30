from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StoryWordRange:
    cell_id: str
    start: int
    end: int

    def overlaps(self, other: StoryWordRange) -> bool:
        return self.cell_id == other.cell_id and self.start < other.end and other.start < self.end
