from __future__ import annotations

from collections.abc import Iterator, Sequence

from authordoc.iterators import prose_cells_iterator
from authordoc.storydoc import cell
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


class StoryLinesIterator:
    """The story itself, line by line: the prose of the markdown cells,
    by the line of the document each is written on."""

    def __init__(
        self, document: storydoc.Document, cells: Sequence[cell.Cell] | None = None
    ) -> None:
        self._document = document
        self._cells = cells

    def __iter__(self) -> Iterator[tuple[int, str]]:
        lines = self._document.lines
        line_indices_by_cell: list[list[int]] = []
        in_cell = False
        for index, line in enumerate(lines):
            if parser.SUGGESTION_MARKER.match(line):
                in_cell = False
                continue
            if parser.MARKER.match(line):
                line_indices_by_cell.append([])
                in_cell = True
                continue
            if in_cell and line != "":
                line_indices_by_cell[-1].append(index)

        prose_cells = prose_cells_iterator.ProseCellsIterator(self._document)
        prose_cell_ids = {prose_cell.unique_id for prose_cell in prose_cells}
        document_cells = self._document.cells
        selected_cells = document_cells if self._cells is None else self._cells
        selected_cell_ids = {selected_cell.unique_id for selected_cell in selected_cells}
        for c, line_indices in zip(document_cells, line_indices_by_cell):
            if c.unique_id not in prose_cell_ids or c.unique_id not in selected_cell_ids:
                continue
            if not line_indices:
                continue
            covered_line_indices = list(range(line_indices[0], line_indices[-1] + 1))
            covered_lines = [lines[i] for i in covered_line_indices]
            # A cell's prose may carry the author's own notes, and those are no
            # more story than the markers around them.
            content_ranges = parser.split_comments(covered_lines, covered_line_indices)
            for range_start, range_end in content_ranges:
                for index in range(range_start, range_end + 1):
                    if lines[index].strip():
                        yield index, lines[index]
