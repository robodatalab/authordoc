import { deserializeKind } from "./storydoc/parser";
import { withSynchronizedPassages } from "./passages_synchronizer";
import { type Document } from "./storydoc/storydoc";
import { ABOUT } from "./storydoc/cells/about_cell";
import { BLURB } from "./storydoc/cells/blurb_cell";
import type { Cell } from "./storydoc/cell";
import { CHAPTER } from "./storydoc/cells/chapter_cell";
import { CHARACTER } from "./storydoc/cells/character_cell";
import { DISCLAIMER } from "./storydoc/cells/disclaimer_cell";
import { PART } from "./storydoc/cells/part_cell";
import { PLACE } from "./storydoc/cells/place_cell";
import { PLOT } from "./storydoc/cells/plot_cell";
import { RECAP } from "./storydoc/cells/recap_cell";
import { SALIENT_CONCEPT } from "./storydoc/cells/salient_concept_cell";
import { TABLE_OF_CONTENTS } from "./storydoc/cells/table_of_contents_cell";
import { TITLE_PAGE } from "./storydoc/cells/title_page_cell";

export interface SectionCell {
    serialize(): string;
    readonly uniqueId: string;
}

export interface Section<CellInTheDocument extends SectionCell> {
    cell: CellInTheDocument;
    subsections: Section<CellInTheDocument>[];
}

export interface SectionLocation<CellInTheDocument extends SectionCell> {
    section: Section<CellInTheDocument>;
    siblings: Section<CellInTheDocument>[];
    ancestors: Section<CellInTheDocument>[];
}

const NON_STORY_KINDS = new Set([
    TITLE_PAGE,
    TABLE_OF_CONTENTS,
    DISCLAIMER,
    ABOUT,
    BLURB,
    RECAP,
    SALIENT_CONCEPT,
    PLOT,
    CHARACTER,
    PLACE,
]);

export function isOutsideStory(kind: string): boolean {
    return NON_STORY_KINDS.has(kind);
}

export function isSectionStart(kind: string): boolean {
    return kind === PART || kind === CHAPTER;
}

export function sectionCanContain(
    sectionKind: string,
    kind: string,
): boolean {
    if (isOutsideStory(kind)) {
        return false;
    }
    if (sectionKind === PART) {
        return kind !== PART;
    }
    return sectionKind === CHAPTER && !isSectionStart(kind);
}

export function cellsBySection<CellInTheDocument extends SectionCell>(
    cells: readonly CellInTheDocument[],
): Section<CellInTheDocument>[] {
    const rootSections: Section<CellInTheDocument>[] = [];
    const openSections: Section<CellInTheDocument>[] = [];
    for (const cell of cells) {
        const cellText = cell.serialize();
        const kind = deserializeKind(cellText);
        while (openSections.length > 0) {
            const lastSection = openSections[openSections.length - 1];
            const sectionText = lastSection.cell.serialize();
            const sectionKind = deserializeKind(sectionText);
            if (sectionCanContain(sectionKind, kind)) {
                break;
            }
            openSections.pop();
        }
        const section: Section<CellInTheDocument> = {
            cell,
            subsections: [],
        };
        (openSections[openSections.length - 1]?.subsections ?? rootSections).push(
            section,
        );
        openSections.push(section);
    }
    return rootSections;
}

export function sectionCells<CellInTheDocument extends SectionCell>(
    section: Section<CellInTheDocument>,
): CellInTheDocument[] {
    const cellsInSection = section.subsections.flatMap((subsection) =>
        sectionCells(subsection),
    );
    return [section.cell, ...cellsInSection];
}

export function findSectionLocation<CellInTheDocument extends SectionCell>(
    sections: Section<CellInTheDocument>[],
    cellId: string,
    ancestors: Section<CellInTheDocument>[] = [],
): SectionLocation<CellInTheDocument> | undefined {
    for (const section of sections) {
        if (section.cell.uniqueId === cellId) {
            return { section, siblings: sections, ancestors: ancestors };
        }
        const location = findSectionLocation(section.subsections, cellId, [
            ...ancestors,
            section,
        ]);
        if (location) {
            return location;
        }
    }
    return undefined;
}

function cellIndex(document: Document, cell: Cell): number {
    return document.cells.findIndex(
        (documentCell) => documentCell.uniqueId === cell.uniqueId,
    );
}

function endOfSection(
    document: Document,
    section: Section<Cell>,
): number {
    const sectionStart = cellIndex(document, section.cell);
    const cellsInSection = sectionCells(section);
    return sectionStart + cellsInSection.length;
}

function moveSection(
    document: Document,
    section: Section<Cell>,
    targetIndex: number,
): Document {
    const sectionStart = cellIndex(document, section.cell);
    const cellsInSection = sectionCells(section);
    const newDocument = document.clone();
    const cells = [...newDocument.cells];
    const moved = cells.splice(sectionStart, cellsInSection.length);
    const adjustedTargetIndex =
        targetIndex > sectionStart ? targetIndex - cellsInSection.length : targetIndex;
    cells.splice(adjustedTargetIndex, 0, ...moved);
    newDocument.setCells(cells);
    const movedDocument = withSynchronizedPassages(document, newDocument);
    return movedDocument;
}

/**
 * The document with the section the cell opens moved up past the section
 * before it; the same document when there is none to move past.
 */
export function moveSectionUp(document: Document, cellId: string): Document {
    const sections = cellsBySection(document.cells);
    const location = findSectionLocation(sections, cellId);
    if (!location) {
        return document;
    }
    const { section, siblings: among, ancestors: under } = location;
    const siblingIndex = among.indexOf(section);
    const previousSection = among[siblingIndex - 1] ?? under[under.length - 1];
    if (!previousSection) {
        return document;
    }
    const targetIndex = cellIndex(document, previousSection.cell);
    const moved = moveSection(document, section, targetIndex);
    return moved;
}

/**
 * The document with the section the cell opens moved down past the section
 * after it; the same document when there is none to move past.
 */
export function moveSectionDown(document: Document, cellId: string): Document {
    const sections = cellsBySection(document.cells);
    const location = findSectionLocation(sections, cellId);
    if (!location) {
        return document;
    }
    const { section, siblings: among, ancestors: under } = location;
    const siblingIndex = among.indexOf(section);
    const nextSection = among[siblingIndex + 1];
    if (nextSection) {
        const targetIndex = endOfSection(document, nextSection);
        const moved = moveSection(document, section, targetIndex);
        return moved;
    }
    const parentSection = under[under.length - 1];
    if (!parentSection) {
        return document;
    }
    const parentSectionEnd = endOfSection(document, parentSection);
    const indexAfterParentSection = parentSectionEnd + 1;
    if (indexAfterParentSection > document.cells.length) {
        return document;
    }
    const moved = moveSection(document, section, indexAfterParentSection);
    return moved;
}

/**
 * The document without the section the cell opens; the same document when no
 * section opens with it.
 */
export function removeSection(document: Document, cellId: string): Document {
    const sections = cellsBySection(document.cells);
    const location = findSectionLocation(sections, cellId);
    if (!location) {
        return document;
    }
    const sectionStart = cellIndex(document, location.section.cell);
    const cellsInSection = sectionCells(location.section);
    const newDocument = document.clone();
    const cells = [...newDocument.cells];
    cells.splice(sectionStart, cellsInSection.length);
    newDocument.setCells(cells);
    const removed = withSynchronizedPassages(document, newDocument);
    return removed;
}
