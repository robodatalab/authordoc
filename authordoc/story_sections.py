from __future__ import annotations

from dataclasses import dataclass, field

from authordoc import passages_synchronizer
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


@dataclass(eq=False)
class CellsInASection:
    cell: cell.Cell
    within: list[CellsInASection] = field(default_factory=list)


@dataclass(frozen=True)
class WhereACellStands:
    section: CellsInASection
    among: list[CellsInASection]
    under: tuple[CellsInASection, ...]


_KINDS_THAT_STAND_OUTSIDE_THE_STORY = frozenset(
    {
        cells.TITLE_PAGE,
        cells.TABLE_OF_CONTENTS,
        cells.DISCLAIMER,
        cells.ABOUT,
        cells.BLURB,
        cells.RECAP,
        cells.SALIENT_CONCEPT,
        cells.PLOT,
        cells.CHARACTER,
        cells.PLACE,
    }
)


def stands_outside_the_story(kind: str) -> bool:
    return kind in _KINDS_THAT_STAND_OUTSIDE_THE_STORY


def opens_a_section(kind: str) -> bool:
    return kind in (cells.PART, cells.CHAPTER)


def a_section_of_kind_holds(section_kind: str, kind: str) -> bool:
    if stands_outside_the_story(kind):
        return False
    if section_kind == cells.PART:
        return kind != cells.PART
    return section_kind == cells.CHAPTER and not opens_a_section(kind)


def cells_by_section(document_cells: list[cell.Cell]) -> list[CellsInASection]:
    whole_document: list[CellsInASection] = []
    open_sections: list[CellsInASection] = []
    for c in document_cells:
        cell_text = c.serialize()
        kind = parser.deserialize_kind(cell_text)
        while open_sections:
            section_text = open_sections[-1].cell.serialize()
            section_kind = parser.deserialize_kind(section_text)
            if a_section_of_kind_holds(section_kind, kind):
                break
            open_sections.pop()
        section = CellsInASection(c)
        holder = open_sections[-1].within if open_sections else whole_document
        holder.append(section)
        open_sections.append(section)
    return whole_document


def cells_within_a_section(section: CellsInASection) -> list[cell.Cell]:
    cells_held = [
        c for held in section.within for c in cells_within_a_section(held)
    ]
    return [section.cell, *cells_held]


def where_a_cell_stands(
    sections: list[CellsInASection],
    cell_id: str,
    under: tuple[CellsInASection, ...] = (),
) -> WhereACellStands | None:
    for section in sections:
        if section.cell.unique_id == cell_id:
            return WhereACellStands(section, sections, under)
        standing = where_a_cell_stands(section.within, cell_id, (*under, section))
        if standing:
            return standing
    return None


def _where_the_cell_stands(document: storydoc.Document, c: cell.Cell) -> int:
    return next(
        (
            index
            for index, in_the_document in enumerate(document.cells)
            if in_the_document.unique_id == c.unique_id
        ),
        -1,
    )


def _end_of_section(document: storydoc.Document, section: CellsInASection) -> int:
    stands_at = _where_the_cell_stands(document, section.cell)
    cells_held = cells_within_a_section(section)
    return stands_at + len(cells_held)


def _move_section(document: storydoc.Document, section: CellsInASection, lands: int) -> storydoc.Document:
    stands_at = _where_the_cell_stands(document, section.cell)
    cells_held = cells_within_a_section(section)
    document_cells = document.cells
    moved = document_cells[stands_at : stands_at + len(cells_held)]
    del document_cells[stands_at : stands_at + len(cells_held)]
    lands_after_the_move = lands - len(cells_held) if lands > stands_at else lands
    document_cells[lands_after_the_move:lands_after_the_move] = moved
    new_document = document.with_cells(document_cells)
    moved_document = passages_synchronizer.with_synchronized_passages(document, new_document)
    return moved_document


def move_the_section_up(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document with the section the cell opens moved up past the section
    before it; the same document when there is none to move past."""
    sections = cells_by_section(document.cells)
    standing = where_a_cell_stands(sections, cell_id)
    if standing is None:
        return document
    stands_among_at = standing.among.index(standing.section)
    if stands_among_at > 0:
        goes_before = standing.among[stands_among_at - 1]
    elif standing.under:
        goes_before = standing.under[-1]
    else:
        return document
    lands = _where_the_cell_stands(document, goes_before.cell)
    moved = _move_section(document, standing.section, lands)
    return moved


def move_the_section_down(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document with the section the cell opens moved down past the section
    after it; the same document when there is none to move past."""
    sections = cells_by_section(document.cells)
    standing = where_a_cell_stands(sections, cell_id)
    if standing is None:
        return document
    stands_among_at = standing.among.index(standing.section)
    if stands_among_at + 1 < len(standing.among):
        next_in_the_scope = standing.among[stands_among_at + 1]
        lands = _end_of_section(document, next_in_the_scope)
        moved = _move_section(document, standing.section, lands)
        return moved
    if not standing.under:
        return document
    scope_it_leaves = standing.under[-1]
    end_of_the_scope = _end_of_section(document, scope_it_leaves)
    past_the_cell_that_ends_the_scope = end_of_the_scope + 1
    if past_the_cell_that_ends_the_scope > len(document.cells):
        return document
    moved = _move_section(document, standing.section, past_the_cell_that_ends_the_scope)
    return moved


def remove_the_section(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document without the section the cell opens; the same document when
    no section opens with it."""
    sections = cells_by_section(document.cells)
    standing = where_a_cell_stands(sections, cell_id)
    if standing is None:
        return document
    stands_at = _where_the_cell_stands(document, standing.section.cell)
    cells_held = cells_within_a_section(standing.section)
    document_cells = document.cells
    del document_cells[stands_at : stands_at + len(cells_held)]
    new_document = document.with_cells(document_cells)
    removed = passages_synchronizer.with_synchronized_passages(document, new_document)
    return removed
