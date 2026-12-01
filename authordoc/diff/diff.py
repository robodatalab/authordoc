from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from authordoc import parser
from authordoc.diff import author_doc_change
from authordoc.diff import changes
from authordoc.parser import change_markers
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion
from authordoc.visitors import marker_attributes


@dataclass(frozen=True)
class AuthorDocDiff:
    changes: list[author_doc_change.AuthorDocChange]

    @classmethod
    def diff(cls, lhs: storydoc.Document, rhs: storydoc.Document) -> AuthorDocDiff:
        result_diff: list[author_doc_change.AuthorDocChange] = []
        cell_ids_in_lhs = [cell.unique_id for cell in lhs.cells]
        cell_ids_in_rhs = [cell.unique_id for cell in rhs.cells]

        for cell_index in reversed(range(len(lhs.cells))):
            cell_in_lhs = lhs.cells[cell_index]
            if cell_in_lhs.unique_id not in cell_ids_in_rhs:
                suggestion_in_lhs = lhs.suggestion_for(cell_in_lhs.unique_id)
                removed = changes.CellRemoved(cell_index, cell_in_lhs, suggestion_in_lhs)
                result_diff.append(removed)

        cell_ids_before = [cell_id for cell_id in cell_ids_in_lhs if cell_id in cell_ids_in_rhs]
        cell_ids_after = [cell_id for cell_id in cell_ids_in_rhs if cell_id in cell_ids_in_lhs]
        if cell_ids_before != cell_ids_after:
            moved = changes.CellsMoved(cell_ids_before, cell_ids_after)
            result_diff.append(moved)

        marker_attributes_of = marker_attributes.MarkerAttributes()
        for cell_index, cell_in_rhs in enumerate(rhs.cells):
            cell_in_lhs = lhs.cell_with_id(cell_in_rhs.unique_id)
            if cell_in_lhs is None:
                suggestion_in_rhs = rhs.suggestion_for(cell_in_rhs.unique_id)
                added = changes.CellAdded(cell_index, cell_in_rhs, suggestion_in_rhs)
                result_diff.append(added)
                continue
            marker_in_lhs = parser.marker_for(cell_in_lhs, marker_attributes_of)
            marker_in_rhs = parser.marker_for(cell_in_rhs, marker_attributes_of)
            if marker_in_lhs != marker_in_rhs:
                header_before = cell_in_lhs.with_source("")
                header_after = cell_in_rhs.with_source("")
                header_changed = changes.CellHeaderChanged(header_before, header_after)
                result_diff.append(header_changed)
            if cell_in_lhs.source != cell_in_rhs.source:
                text_changed = changes.CellTextChanged.between(cell_in_rhs.unique_id, cell_in_lhs.source, cell_in_rhs.source)
                result_diff.append(text_changed)

        cell_ids_suggested = list(
            dict.fromkeys(
                [
                    *(held.cell_id for held in lhs.suggestions),
                    *(held.cell_id for held in rhs.suggestions),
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
                cell_suggestion_changed = changes.CellSuggestionChanged(cell_id, lhs_suggestion, rhs_suggestion)
                result_diff.append(cell_suggestion_changed)

        difference = cls(result_diff)
        return difference

    @classmethod
    def from_suggestion(cls, suggestion: suggestion.Suggestion) -> AuthorDocDiff:
        result_diff = [
            change_markers.change_from_marker(change_marker, suggestion.cell_id) for change_marker in suggestion.change_markers
        ]
        from_the_suggestion = cls(result_diff)
        return from_the_suggestion

    def to_suggestion(self, cell_id: str) -> suggestion.Suggestion:
        change_markers_of = change_markers.ChangeMarkers()
        markers_of_the_changes = [change.accept(change_markers_of) for change in self.changes]
        suggestion_of_the_diff = suggestion.Suggestion(cell_id, markers_of_the_changes)
        return suggestion_of_the_diff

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

    def apply_the_diff(self, document: storydoc.Document) -> storydoc.Document:
        applied = document
        for change in self.changes:
            applied = change.apply(applied)
        return applied
