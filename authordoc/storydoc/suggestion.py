from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from authordoc.storydoc import parser

_CELL_ID = "id"


@dataclass(frozen=True)
class ChangeMarker:
    change: str
    attributes: dict[str, str]

    def serialize(self) -> str:
        serialized_attributes = "".join(f' {name}="{parser.escape_attribute_value(value)}"' for name, value in self.attributes.items())
        marker = f"<!-- change: {self.change}{serialized_attributes} -->"
        return marker

    @classmethod
    def deserialize(cls, text: str) -> ChangeMarker:
        change_marker_match = parser.CHANGE_MARKER.match(text)
        if change_marker_match is None:
            raise ValueError(f'No change marker is written as "{text}"')
        change = change_marker_match.group(1)
        serialized_attributes = change_marker_match.group(2)
        attributes = parser.parse_attributes(serialized_attributes)
        change_marker = cls(change, attributes)
        return change_marker

    def __str__(self) -> str:
        marker = self.serialize()
        return marker


@dataclass(frozen=True)
class Suggestion:
    cell_id: str
    change_markers: Sequence[ChangeMarker]

    def __post_init__(self) -> None:
        object.__setattr__(self, "change_markers", tuple(self.change_markers))

    def serialize(self) -> str:
        escaped_cell_id = parser.escape_attribute_value(self.cell_id)
        marker = f'<!-- suggestion: {_CELL_ID}="{escaped_cell_id}" -->'
        change_lines = [change_marker.serialize() for change_marker in self.change_markers]
        text = "\n".join([marker, *change_lines])
        return text

    @classmethod
    def deserialize(cls, text: str) -> Suggestion:
        lines = text.split("\n")
        marker = lines[0]
        suggestion_marker_match = parser.SUGGESTION_MARKER.match(marker)
        if suggestion_marker_match is None:
            raise ValueError(f'No suggestion marker is written as "{marker}"')
        serialized_attributes = suggestion_marker_match.group(1)
        attributes = parser.parse_attributes(serialized_attributes)
        cell_id = attributes.get(_CELL_ID, "")
        change_markers = [ChangeMarker.deserialize(line) for line in lines[1:]]
        suggestion = cls(cell_id, change_markers)
        return suggestion

    def __str__(self) -> str:
        serialized = self.serialize()
        text = f"{serialized}\n"
        return text
