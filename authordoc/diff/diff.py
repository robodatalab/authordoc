from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from authordoc.diff import author_doc_change
from authordoc.diff import changes
from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc
from authordoc.storydoc import suggestion


@dataclass(frozen=True)
class AuthorDocDiff:
    changes: list[author_doc_change.AuthorDocChange]

    @classmethod
    def diff(cls, lhs: storydoc.Document, rhs: storydoc.Document) -> AuthorDocDiff:
        result_diff: list[author_doc_change.AuthorDocChange] = []
        cell_ids_in_lhs = [cell.unique_id for cell in lhs.cells]
        cell_ids_in_rhs = [cell.unique_id for cell in rhs.cells]

        for cell_index in reversed(range(len(lhs.cells))):
            lhs_cell = lhs.cells[cell_index]
            if lhs_cell.unique_id not in cell_ids_in_rhs:
                suggestion_in_lhs = lhs.suggestion_for(lhs_cell.unique_id)
                removed_cell = lhs_cell.clone()
                removed = changes.CellRemoved(cell_index, removed_cell, suggestion_in_lhs)
                result_diff.append(removed)

        cell_ids_before = [cell_id for cell_id in cell_ids_in_lhs if cell_id in cell_ids_in_rhs]
        cell_ids_after = [cell_id for cell_id in cell_ids_in_rhs if cell_id in cell_ids_in_lhs]
        if cell_ids_before != cell_ids_after:
            moved = changes.CellsMoved(cell_ids_before, cell_ids_after)
            result_diff.append(moved)

        for cell_index, cell_in_rhs in enumerate(rhs.cells):
            cell_in_lhs = lhs.cell_with_id(cell_in_rhs.unique_id)
            if cell_in_lhs is None:
                suggestion_in_rhs = rhs.suggestion_for(cell_in_rhs.unique_id)
                added_cell = cell_in_rhs.clone()
                added = changes.CellAdded(cell_index, added_cell, suggestion_in_rhs)
                result_diff.append(added)
                continue
            serialized_cell_in_lhs = cell_in_lhs.serialize()
            serialized_cell_in_rhs = cell_in_rhs.serialize()
            header_before = _deserialize_header(serialized_cell_in_lhs)
            header_after = _deserialize_header(serialized_cell_in_rhs)
            serialized_header_before = header_before.serialize()
            serialized_header_after = header_after.serialize()
            if serialized_header_before != serialized_header_after:
                header_changed = changes.CellHeaderChanged(header_before, header_after)
                result_diff.append(header_changed)
            source_in_lhs = parser.deserialize_source(serialized_cell_in_lhs)
            source_in_rhs = parser.deserialize_source(serialized_cell_in_rhs)
            if source_in_lhs != source_in_rhs:
                text_changed = changes.CellTextChanged.from_texts(cell_in_rhs.unique_id, source_in_lhs, source_in_rhs)
                result_diff.append(text_changed)

        suggested_cell_ids = list(
            dict.fromkeys(
                [
                    *(document_suggestion.cell_id for document_suggestion in lhs.suggestions),
                    *(document_suggestion.cell_id for document_suggestion in rhs.suggestions),
                ]
            )
        )
        for cell_id in suggested_cell_ids:
            if cell_id not in cell_ids_in_lhs or cell_id not in cell_ids_in_rhs:
                continue
            lhs_suggestion = lhs.suggestion_for(cell_id)
            rhs_suggestion = rhs.suggestion_for(cell_id)
            lhs_suggestion_str = None if lhs_suggestion is None else str(lhs_suggestion)
            rhs_suggestion_str = None if rhs_suggestion is None else str(rhs_suggestion)
            if lhs_suggestion_str != rhs_suggestion_str:
                cell_suggestion_changed = changes.CellSuggestionChanged(cell_id, lhs_suggestion, rhs_suggestion)
                result_diff.append(cell_suggestion_changed)

        document_diff = cls(result_diff)
        return document_diff

    @classmethod
    def from_suggestion(cls, source_suggestion: suggestion.Suggestion) -> AuthorDocDiff:
        change_types: dict[str, type[author_doc_change.AuthorDocChange]] = {
            changes.CELL_ADDED: changes.CellAdded,
            changes.CELL_REMOVED: changes.CellRemoved,
            changes.CELLS_MOVED: changes.CellsMoved,
            changes.CELL_HEADER_CHANGED: changes.CellHeaderChanged,
            changes.CELL_TEXT_CHANGED: changes.CellTextChanged,
            changes.CELL_SUGGESTION_CHANGED: changes.CellSuggestionChanged,
        }
        deserialized_changes: list[author_doc_change.AuthorDocChange] = []
        for change_marker in source_suggestion.change_markers:
            change_type = change_types.get(change_marker.change)
            if change_type is None:
                raise ValueError(f'No change is written as "{change_marker.change}"')
            change_text = change_marker.serialize()
            change = change_type.deserialize(change_text, source_suggestion.cell_id)
            deserialized_changes.append(change)
        suggestion_diff = cls(deserialized_changes)
        return suggestion_diff

    def to_suggestion(self, cell_id: str) -> suggestion.Suggestion:
        change_markers: list[suggestion.ChangeMarker] = []
        for change in self.changes:
            change_text = change.serialize()
            change_marker = suggestion.ChangeMarker.deserialize(change_text)
            change_markers.append(change_marker)
        diff_suggestion = suggestion.Suggestion(cell_id, change_markers)
        return diff_suggestion

    def is_empty(self) -> bool:
        return not self.changes

    def concat(self, other_diffs: Sequence[AuthorDocDiff]) -> AuthorDocDiff:
        other_changes = [change for diff in other_diffs for change in diff.changes]
        concatenated_diff = AuthorDocDiff([*self.changes, *other_changes])
        return concatenated_diff

    def invert(self) -> AuthorDocDiff:
        changes_in_reverse = reversed(self.changes)
        inverted_changes = [change.invert() for change in changes_in_reverse]
        inverse = AuthorDocDiff(inverted_changes)
        return inverse

    def apply(self, document: storydoc.Document) -> storydoc.Document:
        updated_document = document.clone()
        for change in self.changes:
            updated_document = change.apply(updated_document)
        return updated_document


def _deserialize_header(cell_text: str) -> cell.Cell:
    kind = parser.deserialize_kind(cell_text)
    unique_id = parser.deserialize_unique_id(cell_text)
    attributes = parser.deserialize_attributes(cell_text)
    folded = parser.deserialize_folded(cell_text)
    header_text = parser.serialize_cell(kind, unique_id, attributes, folded, "")
    header_document = storydoc.Document.deserialize(header_text)
    header_cells = header_document.cells
    return header_cells[0]
