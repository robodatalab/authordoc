from __future__ import annotations

from authordoc import diff
from authordoc.diff import changes
from authordoc.parser import parser
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import suggestion
from authordoc.visitors import marker_attributes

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


def _cell_of_the_change(kind: str, header: dict[str, str], source: str, cell_id: str) -> cell.Cell:
    attrs = dict(header)
    folded = attrs.pop(marker_attributes.FOLDED, "") == marker_attributes.TRUE
    c = parser.cell_from_marker(kind, attrs, source, folded, None, cell_id)
    return c


def change_from_marker(change_marker: suggestion.ChangeMarker, cell_id: str) -> diff.AuthorDocChange:
    change = change_marker.change
    attrs = change_marker.attributes
    kind = attrs.get(_KIND, cells.MARKDOWN)
    text = attrs.get(_TEXT, "")
    header_before = _attributes_prefixed(_BEFORE, attrs)
    header_after = _attributes_prefixed(_AFTER, attrs)
    if change == _CELL_ADDED:
        cell_index = int(attrs[_AT])
        c = _cell_of_the_change(kind, header_after, text, cell_id)
        return changes.CellAdded(cell_index, c)
    if change == _CELL_REMOVED:
        cell_index = int(attrs[_AT])
        c = _cell_of_the_change(kind, header_before, text, cell_id)
        return changes.CellRemoved(cell_index, c)
    if change == _CELLS_MOVED:
        cell_ids_before = attrs.get(_CELL_IDS_BEFORE, "").split(_CELL_IDS_SEPARATOR)
        cell_ids_after = attrs.get(_CELL_IDS_AFTER, "").split(_CELL_IDS_SEPARATOR)
        return changes.CellsMoved(cell_ids_before, cell_ids_after)
    if change == _CELL_HEADER_CHANGED:
        before = _cell_of_the_change(kind, header_before, "", cell_id)
        after = _cell_of_the_change(kind, header_after, "", cell_id)
        return changes.CellHeaderChanged(before, after)
    if change == _CELL_TEXT_CHANGED:
        from_character = int(attrs[_FROM])
        text_removed = attrs.get(_TEXT_REMOVED, "")
        text_written = attrs.get(_TEXT_WRITTEN, "")
        return changes.CellTextChanged(cell_id, from_character, text_removed, text_written)
    raise ValueError(f'No change is written as "{change}"')


class ChangeMarkers(diff.AuthorDocChangeVisitor[suggestion.ChangeMarker]):
    def __init__(self) -> None:
        self._marker_attributes = marker_attributes.MarkerAttributes()

    def visit_cell_added(self, cell_added: changes.CellAdded) -> suggestion.ChangeMarker:
        header = self._header_of(cell_added.cell)
        header_after = _prefixed(_AFTER, header)
        cell_index = str(cell_added.cell_index)
        attributes = {_AT: cell_index, _KIND: cell_added.cell.kind, _TEXT: cell_added.cell.source, **header_after}
        marker = suggestion.ChangeMarker(_CELL_ADDED, attributes)
        return marker

    def visit_cell_removed(self, cell_removed: changes.CellRemoved) -> suggestion.ChangeMarker:
        header = self._header_of(cell_removed.cell)
        header_before = _prefixed(_BEFORE, header)
        cell_index = str(cell_removed.cell_index)
        attributes = {_AT: cell_index, _KIND: cell_removed.cell.kind, _TEXT: cell_removed.cell.source, **header_before}
        marker = suggestion.ChangeMarker(_CELL_REMOVED, attributes)
        return marker

    def visit_cells_moved(self, cells_moved: changes.CellsMoved) -> suggestion.ChangeMarker:
        cell_ids_before = _CELL_IDS_SEPARATOR.join(cells_moved.cell_ids_before)
        cell_ids_after = _CELL_IDS_SEPARATOR.join(cells_moved.cell_ids_after)
        attributes = {_CELL_IDS_BEFORE: cell_ids_before, _CELL_IDS_AFTER: cell_ids_after}
        marker = suggestion.ChangeMarker(_CELLS_MOVED, attributes)
        return marker

    def visit_cell_header_changed(self, cell_header_changed: changes.CellHeaderChanged) -> suggestion.ChangeMarker:
        before = self._header_of(cell_header_changed.header_before)
        after = self._header_of(cell_header_changed.header_after)
        header_before = _prefixed(_BEFORE, before)
        header_after = _prefixed(_AFTER, after)
        attributes = {_KIND: cell_header_changed.header_after.kind, **header_before, **header_after}
        marker = suggestion.ChangeMarker(_CELL_HEADER_CHANGED, attributes)
        return marker

    def visit_cell_text_changed(self, cell_text_changed: changes.CellTextChanged) -> suggestion.ChangeMarker:
        from_character = str(cell_text_changed.from_character)
        attributes = {
            _FROM: from_character,
            _TEXT_REMOVED: cell_text_changed.text_removed,
            _TEXT_WRITTEN: cell_text_changed.text_written,
        }
        marker = suggestion.ChangeMarker(_CELL_TEXT_CHANGED, attributes)
        return marker

    def visit_cell_suggestion_changed(self, cell_suggestion_changed: changes.CellSuggestionChanged) -> suggestion.ChangeMarker:
        message = f"A suggestion cannot carry a change to the suggestion for cell {cell_suggestion_changed.cell_id}"
        raise ValueError(message)

    def _header_of(self, c: cell.Cell) -> dict[str, str]:
        attributes_of_the_kind = c.accept(self._marker_attributes)
        folded = {marker_attributes.FOLDED: marker_attributes.TRUE} if c.folded else {}
        header = {**attributes_of_the_kind, **folded}
        return header
