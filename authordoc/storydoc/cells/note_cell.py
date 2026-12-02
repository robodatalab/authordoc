from __future__ import annotations

from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import parser


NOTE = "note"


class NoteCell(cell.Cell):
    def __init__(
        self,
        note_text: str = "",
        folded: bool = False,
        unique_id: str | None = None,
    ) -> None:
        if unique_id is None:
            random_uuid = uuid4()
            unique_id = str(random_uuid)
        super().__init__(unique_id)
        self._note_text = note_text
        self._folded = folded

    @property
    def note_text(self) -> str:
        return self._note_text

    def set_note_text(self, note_text: str) -> None:
        self._note_text = note_text

    def get_folded(self) -> bool:
        return self._folded

    def set_folded(self, folded: bool) -> None:
        self._folded = folded

    def clone(self) -> NoteCell:
        cloned_cell = NoteCell(self._note_text, self._folded, self.unique_id)
        return cloned_cell

    def serialize(self) -> str:
        text = parser.serialize_cell(
            NOTE, self.unique_id, {}, self._folded, self.note_text
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> NoteCell:
        note_text = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        note = cls(note_text, folded, unique_id)
        return note
