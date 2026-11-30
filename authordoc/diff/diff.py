from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from authordoc.diff.author_doc_change import AuthorDocChange
from authordoc.diff.change_markers import ChangeMarkers, change_from_marker
from authordoc.diff.changes.cell_added import CellAdded
from authordoc.diff.changes.cell_header_changed import CellHeaderChanged
from authordoc.diff.changes.cell_removed import CellRemoved
from authordoc.diff.changes.cell_suggestion_changed import CellSuggestionChanged
from authordoc.diff.changes.cell_text_changed import CellTextChanged
from authordoc.diff.changes.cells_moved import CellsMoved
from authordoc.parser import marker_for
from authordoc.storydoc import Document
from authordoc.suggestion import Suggestion
from authordoc.visitors.marker_attributes import MarkerAttributes


@dataclass(frozen=True)
class AuthorDocDiff:
    changes: list[AuthorDocChange]

    @classmethod
    def diff(cls, lhs: Document, rhs: Document) -> AuthorDocDiff:
        changes: list[AuthorDocChange] = []
        cell_ids_in_lhs = [cell.unique_id for cell in lhs.cells]
        cell_ids_in_rhs = [cell.unique_id for cell in rhs.cells]

        for cell_index in reversed(range(len(lhs.cells))):
            cell_in_lhs = lhs.cells[cell_index]
            if cell_in_lhs.unique_id not in cell_ids_in_rhs:
                suggestion_in_lhs = lhs.suggestion_for(cell_in_lhs.unique_id)
                removed = CellRemoved(cell_index, cell_in_lhs, suggestion_in_lhs)
                changes.append(removed)

        cell_ids_before = [cell_id for cell_id in cell_ids_in_lhs if cell_id in cell_ids_in_rhs]
        cell_ids_after = [cell_id for cell_id in cell_ids_in_rhs if cell_id in cell_ids_in_lhs]
        if cell_ids_before != cell_ids_after:
            moved = CellsMoved(cell_ids_before, cell_ids_after)
            changes.append(moved)

        marker_attributes = MarkerAttributes()
        for cell_index, cell_in_rhs in enumerate(rhs.cells):
            cell_in_lhs = lhs.cell_with_id(cell_in_rhs.unique_id)
            if cell_in_lhs is None:
                suggestion_in_rhs = rhs.suggestion_for(cell_in_rhs.unique_id)
                added = CellAdded(cell_index, cell_in_rhs, suggestion_in_rhs)
                changes.append(added)
                continue
            marker_in_lhs = marker_for(cell_in_lhs, marker_attributes)
            marker_in_rhs = marker_for(cell_in_rhs, marker_attributes)
            if marker_in_lhs != marker_in_rhs:
                header_before = cell_in_lhs.with_source("")
                header_after = cell_in_rhs.with_source("")
                header_changed = CellHeaderChanged(header_before, header_after)
                changes.append(header_changed)
            if cell_in_lhs.source != cell_in_rhs.source:
                text_changed = CellTextChanged.between(cell_in_rhs.unique_id, cell_in_lhs.source, cell_in_rhs.source)
                changes.append(text_changed)

        cell_ids_suggested = list(
            dict.fromkeys(
                [
                    *(suggestion.cell_id for suggestion in lhs.suggestions),
                    *(suggestion.cell_id for suggestion in rhs.suggestions),
                ]
            )
        )
        for cell_id in cell_ids_suggested:
            if cell_id not in cell_ids_in_lhs or cell_id not in cell_ids_in_rhs:
                continue
            lhs_suggestion = lhs.suggestion_for(cell_id)
            rhs_suggestion = rhs.suggestion_for(cell_id)
            lhs_suggestion_str = None if lhs_suggestion is None else str(lhs_suggestion)
            rhs_suggestion_str = None if rhs_suggestion is None else str(rhs_suggestion)
            if lhs_suggestion_str != rhs_suggestion_str:
                cell_suggestion_changed = CellSuggestionChanged(cell_id, lhs_suggestion, rhs_suggestion)
                changes.append(cell_suggestion_changed)

        difference = cls(changes)
        return difference

    @classmethod
    def from_suggestion(cls, suggestion: Suggestion) -> AuthorDocDiff:
        changes = [
            change_from_marker(change_marker, suggestion.cell_id) for change_marker in suggestion.change_markers
        ]
        from_the_suggestion = cls(changes)
        return from_the_suggestion

    def to_suggestion(self, cell_id: str) -> Suggestion:
        change_markers_of = ChangeMarkers()
        change_markers = [change.accept(change_markers_of) for change in self.changes]
        suggestion = Suggestion(cell_id, change_markers)
        return suggestion

    def empty(self) -> bool:
        return not self.changes

    def followed_by(self, diffs_after_it: Sequence[AuthorDocDiff]) -> AuthorDocDiff:
        changes_after_it = [change for diff in diffs_after_it for change in diff.changes]
        followed = AuthorDocDiff([*self.changes, *changes_after_it])
        return followed

    def invert(self) -> AuthorDocDiff:
        changes_in_reverse = reversed(self.changes)
        inverted_changes = [change.invert() for change in changes_in_reverse]
        inverted = AuthorDocDiff(inverted_changes)
        return inverted

    def apply_the_diff(self, document: Document) -> Document:
        applied = document
        for change in self.changes:
            applied = change.apply(applied)
        return applied
