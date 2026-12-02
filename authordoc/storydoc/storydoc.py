"""A story and the layout it is published in, in one human-readable file.

The file is `<name>.author`, and it is markdown. What makes it a story document
is that the markdown is cut into cells, each opened by a marker that says what
the cell *is*:

    <!-- cell: chapter title="The First Night" -->

    The lantern had gone out again.

    <!-- cell: image src="art/cover.jpg" full-page="yes" -->

The marker is an HTML comment, so every reader that renders markdown renders the
document and shows none of the scaffolding, and every editor that opens text can
edit it. There is no custom editor a person is obliged to use — which is the
whole point of not being a notebook full of escaped JSON strings.

Two properties are load-bearing:

**The format is open.** A cell's type is any name, and this module knows nothing
about most of them. An unrecognised type is carried through parse and save
untouched, so a document written by a newer version — or by hand — survives a
round trip through an older one rather than losing the cells it could not name.

**Plain markdown is already a story document.** A file with no markers at all
parses as one `markdown` cell holding the lot. Nothing has to be converted, and a
document whose markers are all deleted is still the story.

The one ambiguity worth naming: a line inside a cell that itself looks like a
marker opens a new cell. Markdown has the same bargain with fences.
"""

from __future__ import annotations

import warnings
from collections.abc import Sequence
from pathlib import Path

from authordoc.storydoc import cell, cells, parser, suggestion

EXTENSION = ".author"


class Document:
    """An .author document"""

    def __init__(
        self,
        document_cells: Sequence[cell.Cell],
        path: Path | None = None,
        suggestions: Sequence[suggestion.Suggestion] = (),
    ) -> None:
        self._path = path
        self._cells = list(document_cells)
        self._suggestions = list(suggestions)
        orphan_suggestion = next(
            (suggestion for suggestion in self._suggestions if self.cell_with_id(suggestion.cell_id) is None),
            None,
        )
        if orphan_suggestion is not None:
            raise ValueError(
                f"The suggestion is for cell {orphan_suggestion.cell_id}, which the document does not have"
            )

    @classmethod
    def deserialize(cls, text: str, path: Path | None = None) -> Document:
        deserialized_cells = _deserialize_cells(text)
        deserialized_suggestions = _deserialize_suggestions(text)
        document = cls(deserialized_cells, path, deserialized_suggestions)
        return document

    @classmethod
    def from_cells(
        cls, 
        document_cells: Sequence[cell.Cell], path: Path | None = None, 
        suggestions: Sequence[suggestion.Suggestion] = ()) -> Document:
        """A new document made of `document_cells`, in their order. The cells are written
        out and read back, so every cell is as a fresh read of the file gives it,
        with the lines it is written on."""
        document = cls(document_cells, path, suggestions)
        serialized = document.serialize()
        round_tripped_document = cls.deserialize(serialized, path)
        return round_tripped_document

    @property
    def path(self) -> Path | None:
        return self._path

    @property
    def cells(self) -> list[cell.Cell]:
        """The cells, in their order: a copy, so changing it changes no document."""
        cells_copy = list(self._cells)
        return cells_copy

    @property
    def text(self) -> str:
        """Deprecated: use `serialize()`."""
        warnings.warn(
            "Document.text is deprecated; use Document.serialize()", 
            DeprecationWarning, 
            stacklevel=2)
        serialized = self.serialize()
        return serialized

    def serialize(self) -> str:
        parts: list[str] = []
        for c in self._cells:
            cell_text = c.serialize()
            parts.append(cell_text)
            parts.append("")
            cell_suggestion = self.suggestion_for(c.unique_id)
            if cell_suggestion is not None:
                suggestion_text = cell_suggestion.serialize()
                parts.append(suggestion_text)
                parts.append("")
        cell_ids = [c.unique_id for c in self._cells]
        orphan_suggestions = [existing_suggestion for existing_suggestion in self._suggestions if existing_suggestion.cell_id not in cell_ids]
        for orphan_suggestion in orphan_suggestions:
            suggestion_text = orphan_suggestion.serialize()
            parts.append(suggestion_text)
            parts.append("")
        serialized = "\n".join(parts)
        return serialized

    @property
    def suggestions(self) -> list[suggestion.Suggestion]:
        suggestions = list(self._suggestions)
        return suggestions

    def suggestion_for(self, cell_id: str) -> suggestion.Suggestion | None:
        return next((suggestion for suggestion in self._suggestions if suggestion.cell_id == cell_id), None)

    @property
    def lines(self) -> list[str]:
        serialized = self.serialize()
        return serialized.splitlines()

    @classmethod
    def load(cls, path: Path) -> "Document":
        text = path.read_text(encoding="utf-8")
        document = cls.deserialize(text, path)
        return document

    def save(self) -> None:
        assert self._path is not None
        serialized = self.serialize()
        self._path.write_text(serialized, encoding="utf-8")

    def cell_with_id(self, cell_id: str) -> cell.Cell | None:
        return next((cell for cell in self._cells if cell.unique_id == cell_id), None)

    def get_cell(self, cell_type: type[cell.Cell], kind: str) -> cell.Cell | None:
        """The first cell of `cell_type` whose kind is `kind`; None when the
        document has no such cell."""
        for c in self._cells:
            cell_text = c.serialize()
            cell_kind = parser.deserialize_kind(cell_text)
            if isinstance(c, cell_type) and cell_kind == kind:
                return c
        return None

    def with_cells(self, document_cells: Sequence[cell.Cell]) -> Document:
        """A new document made of `document_cells`, in their order: a cell with a new id is
        added where it stands, and a cell left out is removed. No document is
        changed: the one you hold stays as it is."""
        remaining_cell_ids = {c.unique_id for c in document_cells}
        remaining_suggestions = [suggestion for suggestion in self._suggestions if suggestion.cell_id in remaining_cell_ids]
        new_document = Document.from_cells(document_cells, self._path, remaining_suggestions)
        return new_document

    def with_cell(self, c: cell.Cell) -> Document:
        """A new document with `cell` in the place of the cell with its id."""
        updated_cells = [c if existing_cell.unique_id == c.unique_id else existing_cell for existing_cell in self._cells]
        updated_document = self.with_cells(updated_cells)
        return updated_document

    def with_suggestion(self, s: suggestion.Suggestion) -> Document:
        other_suggestions = [existing_suggestion for existing_suggestion in self._suggestions if existing_suggestion.cell_id != s.cell_id]
        updated_document = Document.from_cells(self._cells, self._path, [*other_suggestions, s])
        return updated_document

    def without_suggestion(self, cell_id: str) -> Document:
        other_suggestions = [existing_suggestion for existing_suggestion in self._suggestions if existing_suggestion.cell_id != cell_id]
        updated_document = Document.from_cells(self._cells, self._path, other_suggestions)
        return updated_document

    def __str__(self) -> str:
        return self.serialize()


def _deserialize_cells(text: str) -> list[cell.Cell]:
    cell_types: dict[str, type[cell.Cell]] = {
        cells.MARKDOWN: cells.MarkdownCell,
        cells.CHAPTER: cells.ChapterCell,
        cells.PART: cells.PartCell,
        cells.DIVIDER: cells.DividerCell,
        cells.TITLE_PAGE: cells.TitlePageCell,
        cells.IMAGE: cells.ImageCell,
        cells.TABLE_OF_CONTENTS: cells.TableOfContentsCell,
        cells.DISCLAIMER: cells.DisclaimerCell,
        cells.ABOUT: cells.AboutCell,
        cells.BLURB: cells.BlurbCell,
        cells.NOTE: cells.NoteCell,
        cells.RECAP: cells.RecapCell,
        cells.SALIENT_CONCEPT: cells.SalientConceptCell,
        cells.PLOT: cells.PlotCell,
        cells.CHARACTER: cells.CharacterCell,
        cells.PLACE: cells.PlaceCell,
    }
    deserialized_cells: list[cell.Cell] = []
    cell_lines: list[str] = []

    def close() -> None:
        if cell_lines:
            cell_text = "\n".join(cell_lines)
            kind = parser.deserialize_kind(cell_text)
            cell_type = cell_types.get(kind, cells.UnknownCell)
            c = cell_type.deserialize(cell_text)
            deserialized_cells.append(c)

    for line in text.split("\n"):
        if parser.SUGGESTION_MARKER.match(line):
            close()
            cell_lines = []
            continue
        if not parser.MARKER.match(line):
            if cell_lines:
                cell_lines.append(line)
            continue
        close()
        cell_lines = [line]
    close()
    return deserialized_cells


def _deserialize_suggestions(text: str) -> list[suggestion.Suggestion]:
    deserialized_suggestions: list[suggestion.Suggestion] = []
    suggestion_lines: list[str] = []

    def close() -> None:
        if suggestion_lines:
            suggestion_text = "\n".join(suggestion_lines)
            s = suggestion.Suggestion.deserialize(suggestion_text)
            deserialized_suggestions.append(s)

    for line in text.split("\n"):
        if parser.SUGGESTION_MARKER.match(line):
            close()
            suggestion_lines = [line]
            continue
        if parser.CHANGE_MARKER.match(line) and suggestion_lines:
            suggestion_lines.append(line)
            continue
        if line.strip():
            close()
            suggestion_lines = []
    close()
    return deserialized_suggestions
