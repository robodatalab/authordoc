from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass

from authordoc.diff import author_doc_change
from authordoc.diff import author_doc_change_registry
from authordoc.diff import changes
from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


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
                removed_cell = lhs_cell.clone()
                removed = changes.CellRemoved(cell_index, removed_cell)
                result_diff.append(removed)

        cell_ids_before = [cell_id for cell_id in cell_ids_in_lhs if cell_id in cell_ids_in_rhs]
        cell_ids_after = [cell_id for cell_id in cell_ids_in_rhs if cell_id in cell_ids_in_lhs]
        if cell_ids_before != cell_ids_after:
            moved = changes.CellsMoved(cell_ids_before, cell_ids_after)
            result_diff.append(moved)

        for cell_index, cell_in_rhs in enumerate(rhs.cells):
            cell_in_lhs = lhs.cell_with_id(cell_in_rhs.unique_id)
            if cell_in_lhs is None:
                added_cell = cell_in_rhs.clone()
                added = changes.CellAdded(cell_index, added_cell)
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

        document_diff = cls(result_diff)
        return document_diff

    def serialize(self) -> str:
        serialized_changes = [change.serialize() for change in self.changes]
        changes_fields = [json.loads(serialized_change) for serialized_change in serialized_changes]
        text = json.dumps(changes_fields, separators=(",", ":"), ensure_ascii=False)
        return text

    @classmethod
    def deserialize(cls, text: str) -> AuthorDocDiff:
        changes_fields = json.loads(text)
        if not isinstance(changes_fields, list):
            raise ValueError(f'No diff is written as {text}')
        deserialized_changes: list[author_doc_change.AuthorDocChange] = []
        for change_fields in changes_fields:
            change_text = json.dumps(change_fields, separators=(",", ":"), ensure_ascii=False)
            change = _deserialize_change(change_text)
            deserialized_changes.append(change)
        document_diff = cls(deserialized_changes)
        return document_diff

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


def _deserialize_change(change_text: str) -> author_doc_change.AuthorDocChange:
    change_types = author_doc_change_registry.registered_change_types()
    for change_type in change_types:
        try:
            change = change_type.deserialize(change_text)
        except ValueError:
            continue
        return change
    raise ValueError(f"No registered change can deserialize {change_text}")
