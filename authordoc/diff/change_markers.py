from __future__ import annotations

from authordoc.cells.cell import Cell
from authordoc.cells.markdown_cell import MARKDOWN
from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.diff.author_doc_change_visitor import AuthorDocChangeVisitor
from authordoc.diff.changes.cell_added import CellAdded
from authordoc.diff.changes.cell_header_changed import CellHeaderChanged
from authordoc.diff.changes.cell_removed import CellRemoved
from authordoc.diff.changes.cell_suggestion_changed import CellSuggestionChanged
from authordoc.diff.changes.cell_text_changed import CellTextChanged
from authordoc.diff.changes.cells_moved import CellsMoved
from authordoc.parser import cell_from_marker
from authordoc.suggestion import ChangeMarker
from authordoc.visitors.marker_attributes import FOLDED, TRUE, MarkerAttributes

_CELL_ADDED = "added"
_CELL_REMOVED = "removed"
_CELLS_MOVED = "moved"
_CELL_HEADER_CHANGED = "header"
_CELL_TEXT_CHANGED = "text"

_AT = "at"
_KIND = "kind"
_TEXT = "text"
_FROM = "from"
_TEXT_REMOVED = "removed"
_TEXT_WRITTEN = "written"
_CELL_IDS_BEFORE = "before"
_CELL_IDS_AFTER = "after"
_BEFORE = "before-"
_AFTER = "after-"

_CELL_IDS_SEPARATOR = ","


def _prefixed(prefix: str, attributes: dict[str, str]) -> dict[str, str]:
    attributes_prefixed = {f"{prefix}{name}": value for name, value in attributes.items()}
    return attributes_prefixed


def _attributes_prefixed(prefix: str, attrs: dict[str, str]) -> dict[str, str]:
    attributes = {name[len(prefix) :]: value for name, value in attrs.items() if name.startswith(prefix)}
    return attributes


def _cell_of_the_change(kind: str, header: dict[str, str], source: str, cell_id: str) -> Cell:
    attrs = dict(header)
    folded = attrs.pop(FOLDED, "") == TRUE
    cell = cell_from_marker(kind, attrs, source, folded, None, cell_id)
    return cell


def change_from_marker(change_marker: ChangeMarker, cell_id: str) -> AuthorDocChange:
    change = change_marker.change
    attrs = change_marker.attributes
    kind = attrs.get(_KIND, MARKDOWN)
    text = attrs.get(_TEXT, "")
    header_before = _attributes_prefixed(_BEFORE, attrs)
    header_after = _attributes_prefixed(_AFTER, attrs)
    if change == _CELL_ADDED:
        cell_index = int(attrs[_AT])
        cell = _cell_of_the_change(kind, header_after, text, cell_id)
        return CellAdded(cell_index, cell)
    if change == _CELL_REMOVED:
        cell_index = int(attrs[_AT])
        cell = _cell_of_the_change(kind, header_before, text, cell_id)
        return CellRemoved(cell_index, cell)
    if change == _CELLS_MOVED:
        cell_ids_before = attrs.get(_CELL_IDS_BEFORE, "").split(_CELL_IDS_SEPARATOR)
        cell_ids_after = attrs.get(_CELL_IDS_AFTER, "").split(_CELL_IDS_SEPARATOR)
        return CellsMoved(cell_ids_before, cell_ids_after)
    if change == _CELL_HEADER_CHANGED:
        before = _cell_of_the_change(kind, header_before, "", cell_id)
        after = _cell_of_the_change(kind, header_after, "", cell_id)
        return CellHeaderChanged(before, after)
    if change == _CELL_TEXT_CHANGED:
        from_character = int(attrs[_FROM])
        text_removed = attrs.get(_TEXT_REMOVED, "")
        text_written = attrs.get(_TEXT_WRITTEN, "")
        return CellTextChanged(cell_id, from_character, text_removed, text_written)
    raise ValueError(f'No change is written as "{change}"')


class ChangeMarkers(AuthorDocChangeVisitor[ChangeMarker]):
    def __init__(self) -> None:
        self._marker_attributes = MarkerAttributes()

    def visit_cell_added(self, cell_added: CellAdded) -> ChangeMarker:
        header = self._header_of(cell_added.cell)
        header_after = _prefixed(_AFTER, header)
        cell_index = str(cell_added.cell_index)
        attributes = {_AT: cell_index, _KIND: cell_added.cell.kind, _TEXT: cell_added.cell.source, **header_after}
        marker = ChangeMarker(_CELL_ADDED, attributes)
        return marker

    def visit_cell_removed(self, cell_removed: CellRemoved) -> ChangeMarker:
        header = self._header_of(cell_removed.cell)
        header_before = _prefixed(_BEFORE, header)
        cell_index = str(cell_removed.cell_index)
        attributes = {_AT: cell_index, _KIND: cell_removed.cell.kind, _TEXT: cell_removed.cell.source, **header_before}
        marker = ChangeMarker(_CELL_REMOVED, attributes)
        return marker

    def visit_cells_moved(self, cells_moved: CellsMoved) -> ChangeMarker:
        cell_ids_before = _CELL_IDS_SEPARATOR.join(cells_moved.cell_ids_before)
        cell_ids_after = _CELL_IDS_SEPARATOR.join(cells_moved.cell_ids_after)
        attributes = {_CELL_IDS_BEFORE: cell_ids_before, _CELL_IDS_AFTER: cell_ids_after}
        marker = ChangeMarker(_CELLS_MOVED, attributes)
        return marker

    def visit_cell_header_changed(self, cell_header_changed: CellHeaderChanged) -> ChangeMarker:
        before = self._header_of(cell_header_changed.header_before)
        after = self._header_of(cell_header_changed.header_after)
        header_before = _prefixed(_BEFORE, before)
        header_after = _prefixed(_AFTER, after)
        attributes = {_KIND: cell_header_changed.header_after.kind, **header_before, **header_after}
        marker = ChangeMarker(_CELL_HEADER_CHANGED, attributes)
        return marker

    def visit_cell_text_changed(self, cell_text_changed: CellTextChanged) -> ChangeMarker:
        from_character = str(cell_text_changed.from_character)
        attributes = {
            _FROM: from_character,
            _TEXT_REMOVED: cell_text_changed.text_removed,
            _TEXT_WRITTEN: cell_text_changed.text_written,
        }
        marker = ChangeMarker(_CELL_TEXT_CHANGED, attributes)
        return marker

    def visit_cell_suggestion_changed(self, cell_suggestion_changed: CellSuggestionChanged) -> ChangeMarker:
        message = f"A suggestion cannot carry a change to the suggestion for cell {cell_suggestion_changed.cell_id}"
        raise ValueError(message)

    def _header_of(self, cell: Cell) -> dict[str, str]:
        attributes_of_the_kind = cell.accept(self._marker_attributes)
        folded = {FOLDED: TRUE} if cell.folded else {}
        header = {**attributes_of_the_kind, **folded}
        return header
