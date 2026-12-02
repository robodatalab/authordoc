from __future__ import annotations

from dataclasses import dataclass, field

from authordoc import passages_synchronizer
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


@dataclass(eq=False)
class Section:
    cell: cell.Cell
    subsections: list[Section] = field(default_factory=list)


@dataclass(frozen=True)
class SectionLocation:
    section: Section
    siblings: list[Section]
    ancestors: tuple[Section, ...]


_NON_STORY_KINDS = frozenset(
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


def is_outside_story(kind: str) -> bool:
    return kind in _NON_STORY_KINDS


def is_section_start(kind: str) -> bool:
    return kind in (cells.PART, cells.CHAPTER)


def section_can_contain(section_kind: str, kind: str) -> bool:
    if is_outside_story(kind):
        return False
    if section_kind == cells.PART:
        return kind != cells.PART
    return section_kind == cells.CHAPTER and not is_section_start(kind)


def cells_by_section(document_cells: list[cell.Cell]) -> list[Section]:
    root_sections: list[Section] = []
    open_sections: list[Section] = []
    for c in document_cells:
        cell_text = c.serialize()
        kind = parser.deserialize_kind(cell_text)
        while open_sections:
            section_text = open_sections[-1].cell.serialize()
            section_kind = parser.deserialize_kind(section_text)
            if section_can_contain(section_kind, kind):
                break
            open_sections.pop()
        section = Section(c)
        sibling_sections = open_sections[-1].subsections if open_sections else root_sections
        sibling_sections.append(section)
        open_sections.append(section)
    return root_sections


def section_cells(section: Section) -> list[cell.Cell]:
    cells_in_section = [
        c for subsection in section.subsections for c in section_cells(subsection)
    ]
    return [section.cell, *cells_in_section]


def find_section_location(
    sections: list[Section],
    cell_id: str,
    ancestors: tuple[Section, ...] = (),
) -> SectionLocation | None:
    for section in sections:
        if section.cell.unique_id == cell_id:
            return SectionLocation(section, sections, ancestors)
        location = find_section_location(section.subsections, cell_id, (*ancestors, section))
        if location:
            return location
    return None


def _cell_index(document: storydoc.Document, c: cell.Cell) -> int:
    return next(
        (
            index
            for index, document_cell in enumerate(document.cells)
            if document_cell.unique_id == c.unique_id
        ),
        -1,
    )


def _end_of_section(document: storydoc.Document, section: Section) -> int:
    section_start = _cell_index(document, section.cell)
    cells_in_section = section_cells(section)
    return section_start + len(cells_in_section)


def _move_section(document: storydoc.Document, section: Section, target_index: int) -> storydoc.Document:
    section_start = _cell_index(document, section.cell)
    cells_in_section = section_cells(section)
    new_document = document.clone()
    document_cells = new_document.cells
    moved = document_cells[section_start : section_start + len(cells_in_section)]
    del document_cells[section_start : section_start + len(cells_in_section)]
    adjusted_target_index = target_index - len(cells_in_section) if target_index > section_start else target_index
    document_cells[adjusted_target_index:adjusted_target_index] = moved
    new_document.set_cells(document_cells)
    moved_document = passages_synchronizer.with_synchronized_passages(document, new_document)
    return moved_document


def move_section_up(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document with the section the cell opens moved up past the section
    before it; the same document when there is none to move past."""
    sections = cells_by_section(document.cells)
    location = find_section_location(sections, cell_id)
    if location is None:
        return document
    sibling_index = location.siblings.index(location.section)
    if sibling_index > 0:
        previous_section = location.siblings[sibling_index - 1]
    elif location.ancestors:
        previous_section = location.ancestors[-1]
    else:
        return document
    target_index = _cell_index(document, previous_section.cell)
    moved = _move_section(document, location.section, target_index)
    return moved


def move_section_down(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document with the section the cell opens moved down past the section
    after it; the same document when there is none to move past."""
    sections = cells_by_section(document.cells)
    location = find_section_location(sections, cell_id)
    if location is None:
        return document
    sibling_index = location.siblings.index(location.section)
    if sibling_index + 1 < len(location.siblings):
        next_section = location.siblings[sibling_index + 1]
        target_index = _end_of_section(document, next_section)
        moved = _move_section(document, location.section, target_index)
        return moved
    if not location.ancestors:
        return document
    parent_section = location.ancestors[-1]
    parent_section_end = _end_of_section(document, parent_section)
    index_after_parent_section = parent_section_end + 1
    if index_after_parent_section > len(document.cells):
        return document
    moved = _move_section(document, location.section, index_after_parent_section)
    return moved


def remove_section(document: storydoc.Document, cell_id: str) -> storydoc.Document:
    """The document without the section the cell opens; the same document when
    no section opens with it."""
    sections = cells_by_section(document.cells)
    location = find_section_location(sections, cell_id)
    if location is None:
        return document
    section_start = _cell_index(document, location.section.cell)
    cells_in_section = section_cells(location.section)
    new_document = document.clone()
    document_cells = new_document.cells
    del document_cells[section_start : section_start + len(cells_in_section)]
    new_document.set_cells(document_cells)
    removed = passages_synchronizer.with_synchronized_passages(document, new_document)
    return removed
