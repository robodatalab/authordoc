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
        line_indices_of_cells: list[list[int]] = []
        inside_a_cell = False
        for index, line in enumerate(lines):
            if parser.SUGGESTION_MARKER.match(line):
                inside_a_cell = False
                continue
            if parser.MARKER.match(line):
                line_indices_of_cells.append([])
                inside_a_cell = True
                continue
            if inside_a_cell and line != "":
                line_indices_of_cells[-1].append(index)

        prose_cells = prose_cells_iterator.ProseCellsIterator(self._document)
        prose_cell_ids = {prose_cell.unique_id for prose_cell in prose_cells}
        document_cells = self._document.cells
        cells_to_read = document_cells if self._cells is None else self._cells
        cell_ids_to_read = {cell_to_read.unique_id for cell_to_read in cells_to_read}
        for c, line_indices in zip(document_cells, line_indices_of_cells):
            if c.unique_id not in prose_cell_ids or c.unique_id not in cell_ids_to_read:
                continue
            if not line_indices:
                continue
            covered = list(range(line_indices[0], line_indices[-1] + 1))
            covered_lines = [lines[i] for i in covered]
            # A cell's prose may carry the author's own notes, and those are no
            # more story than the markers around them.
            kept_ranges = parser.split_comments(covered_lines, covered)
            for kept_first, kept_last in kept_ranges:
                for index in range(kept_first, kept_last + 1):
                    if lines[index].strip():
                        yield index, lines[index]
