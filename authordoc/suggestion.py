from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from authordoc.parser import written_attributes


@dataclass(frozen=True)
class ChangeMarker:
    change: str
    attributes: dict[str, str]

    def __str__(self) -> str:
        said = "".join(f' {name}="{written_attributes.written_attribute_value(value)}"' for name, value in self.attributes.items())
        marker = f"<!-- change: {self.change}{said} -->"
        return marker


@dataclass(frozen=True)
class Suggestion:
    cell_id: str
    change_markers: Sequence[ChangeMarker]

    def __post_init__(self) -> None:
        object.__setattr__(self, "change_markers", tuple(self.change_markers))

    def lines(self) -> list[str]:
        cell_id_written = written_attributes.written_attribute_value(self.cell_id)
        marker = f'<!-- suggestion: id="{cell_id_written}" -->'
        changes_written = [str(change_marker) for change_marker in self.change_markers]
        lines = [marker, *changes_written]
        return lines

    def __str__(self) -> str:
        lines = self.lines()
        text = "\n".join([*lines, ""])
        return text
