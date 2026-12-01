from __future__ import annotations

from dataclasses import dataclass, replace

from authordoc import diff
from authordoc.iterators import plots_iterator
from authordoc.iterators import salient_concepts_iterator
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc


@dataclass
class _PassageShift:
    cell_id: str
    start: int
    removed_end: int
    written_end: int
    characters_offset: int


@dataclass
class _Passage:
    cell_id: str
    start: int
    end: int


def synchronize_passages(old_document: storydoc.Document, new_document: storydoc.Document) -> diff.AuthorDocDiff:
    """Updates passage references from Plots and Salient Concepts in response to markdown changes."""
    document_diff = diff.AuthorDocDiff.diff(old_document, new_document)

    passage_shifts: list[_PassageShift] = []
    removed_cell_ids: set[str] = set()
    for change in document_diff.changes:
        if isinstance(change, diff.CellTextChanged):
            removed_length = len(change.text_removed)
            written_length = len(change.text_written)
            shift = _PassageShift(
                cell_id=change.cell_id,
                start=change.from_character,
                removed_end=change.from_character + removed_length,
                written_end=change.from_character + written_length,
                characters_offset=written_length - removed_length,
            )
            passage_shifts.append(shift)
        if isinstance(change, diff.CellRemoved):
            removed_cell_ids.add(change.cell.unique_id)

    updated_cells: dict[str, cell.Cell] = {}
    salient_concepts = salient_concepts_iterator.SalientConceptsIterator(new_document)
    plots = plots_iterator.PlotsIterator(new_document)
    for c in [*salient_concepts, *plots]:
        old_cell = old_document.cell_with_id(c.unique_id)
        old_passages = _to_passages(old_cell)
        passages = _to_passages(c)
        deleted_passage_ids: list[str] = []

        for passage_id, passage in passages.items():
            old_passage = old_passages.get(passage_id)
            if  passage != old_passage:
                continue
            updated_passage = _update_passage_location(passage, passage_shifts)
            if _was_passage_deleted(updated_passage, removed_cell_ids):
                deleted_passage_ids.append(passage_id)
        updated_cell = _from_passages(c, passages, deleted_passage_ids)
        updated_cells[c.unique_id] = updated_cell

    cells_of_updated_document = [updated_cells.get(c.unique_id, c) for c in new_document.cells]
    updated_document = storydoc.Document.from_cells(cells_of_updated_document, new_document.path, new_document.suggestions)
    passages_moved_diff = diff.AuthorDocDiff.diff(new_document, updated_document)
    return passages_moved_diff


def with_synchronized_passages(old_document: storydoc.Document, new_document: storydoc.Document) -> storydoc.Document:
    passages_moved_diff = synchronize_passages(old_document, new_document)
    new_document_with_updated_passages = passages_moved_diff.apply_the_diff(new_document)
    return new_document_with_updated_passages


def _was_passage_deleted(passage: _Passage, removed_cell_ids: set[str]) -> bool:
    cell_was_removed = passage.cell_id in removed_cell_ids
    text_was_removed = passage.start == passage.end
    return cell_was_removed or text_was_removed


def _update_passage_location(passage: _Passage, passage_shifts: list[_PassageShift]) -> _Passage:
    for shift in passage_shifts:
        if passage.cell_id == shift.cell_id:
            if passage.start >= shift.removed_end:
                passage.start += shift.characters_offset
            elif passage.start > shift.start:
                passage.start = shift.start
            if passage.end > shift.removed_end:
                passage.end += shift.characters_offset
            elif passage.end > shift.start:
                passage.end = shift.written_end
    return passage


def _to_passages(c: cell.Cell | None) -> dict[str, _Passage]:
    ranges: dict[str, cells.StoryWordRange] = {}
    if isinstance(c, cells.SalientConceptCell):
        ranges = {reference.reference_id: reference.story_word_range for reference in c.references}
    if isinstance(c, cells.PlotCell):
        ranges = {node.node_id: node.story_word_range for node in c.nodes if node.story_word_range is not None}
    passages: dict[str, _Passage] = {}
    for passage_id, story_word_range in ranges.items():
        passage = _Passage(story_word_range.cell_id, story_word_range.start, story_word_range.end)
        passages[passage_id] = passage
    return passages


def _from_passages(c: cell.Cell, passages: dict[str, _Passage], deleted_passage_ids: list[str]) -> cell.Cell:
    ranges: dict[str, cells.StoryWordRange] = {}
    for passage_id, passage in passages.items():
        if passage_id not in deleted_passage_ids:
            story_word_range = cells.StoryWordRange(passage.cell_id, passage.start, passage.end)
            ranges[passage_id] = story_word_range
    if isinstance(c, cells.SalientConceptCell):
        references = [
            cells.SalientConceptReference(reference_id, story_word_range)
            for reference_id, story_word_range in ranges.items()
        ]
        concept = replace(c, references=references)
        return concept
    if isinstance(c, cells.PlotCell):
        nodes: list[cells.PlotNode] = []
        for node in c.nodes:
            range_of_node = ranges.get(node.node_id)
            node_with_range = node.with_story_word_range(range_of_node)
            nodes.append(node_with_range)
        plot = c.with_nodes(nodes)
        return plot
    return c
