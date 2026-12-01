import type { Cell } from "../storydoc/cell";
import { MARKDOWN } from "../storydoc/cells/markdown_cell";
import { cellFromMarker } from "./parser";
import { ChangeMarker } from "../storydoc/suggestion";
import { FOLDED, MarkerAttributes, TRUE } from "../visitors/marker_attributes";
import type { AuthorDocChange } from "../diff/author_doc_change";
import type { AuthorDocChangeVisitor } from "../diff/author_doc_change_visitor";
import { CellAdded } from "../diff/changes/cell_added";
import { CellHeaderChanged } from "../diff/changes/cell_header_changed";
import { CellRemoved } from "../diff/changes/cell_removed";
import type { CellSuggestionChanged } from "../diff/changes/cell_suggestion_changed";
import { CellTextChanged } from "../diff/changes/cell_text_changed";
import { CellsMoved } from "../diff/changes/cells_moved";

const CELL_ADDED = "added";
const CELL_REMOVED = "removed";
const CELLS_MOVED = "moved";
const CELL_HEADER_CHANGED = "header";
const CELL_TEXT_CHANGED = "text";

const AT = "at";
const KIND = "kind";
const TEXT = "text";
const FROM = "from";
const TEXT_REMOVED = "removed";
const TEXT_WRITTEN = "written";
const CELL_IDS_BEFORE = "before";
const CELL_IDS_AFTER = "after";
const BEFORE = "before-";
const AFTER = "after-";

const CELL_IDS_SEPARATOR = ",";

function prefixed(
    prefix: string,
    attributes: Record<string, string>,
): Record<string, string> {
    const named = Object.entries(attributes).map(([name, value]) => [
        `${prefix}${name}`,
        value,
    ]);
    const attributesPrefixed = Object.fromEntries(named);
    return attributesPrefixed;
}

function attributesPrefixed(
    prefix: string,
    attrs: Record<string, string>,
): Record<string, string> {
    const named = Object.entries(attrs).flatMap(([name, value]) =>
        name.startsWith(prefix) ? [[name.slice(prefix.length), value]] : [],
    );
    const attributes = Object.fromEntries(named);
    return attributes;
}

function cellOfTheChange(
    kind: string,
    header: Record<string, string>,
    source: string,
    cellId: string,
): Cell {
    const folded = header[FOLDED] === TRUE;
    const attrs = { ...header };
    delete attrs[FOLDED];
    const cell = cellFromMarker(kind, attrs, source, folded, null, cellId);
    return cell;
}

export function changeFromMarker(changeMarker: ChangeMarker, cellId: string): AuthorDocChange {
    const change = changeMarker.change;
    const attrs = changeMarker.attributes;
    const kind = attrs[KIND] ?? MARKDOWN;
    const headerBefore = attributesPrefixed(BEFORE, attrs);
    const headerAfter = attributesPrefixed(AFTER, attrs);
    switch (change) {
        case CELL_ADDED: {
            const cellIndex = Number(attrs[AT]);
            const cell = cellOfTheChange(kind, headerAfter, attrs[TEXT] ?? "", cellId);
            return new CellAdded(cellIndex, cell);
        }
        case CELL_REMOVED: {
            const cellIndex = Number(attrs[AT]);
            const cell = cellOfTheChange(kind, headerBefore, attrs[TEXT] ?? "", cellId);
            return new CellRemoved(cellIndex, cell);
        }
        case CELLS_MOVED: {
            const cellIdsWrittenBefore = attrs[CELL_IDS_BEFORE] ?? "";
            const cellIdsWrittenAfter = attrs[CELL_IDS_AFTER] ?? "";
            const cellIdsBefore = cellIdsWrittenBefore.split(CELL_IDS_SEPARATOR);
            const cellIdsAfter = cellIdsWrittenAfter.split(CELL_IDS_SEPARATOR);
            return new CellsMoved(cellIdsBefore, cellIdsAfter);
        }
        case CELL_HEADER_CHANGED: {
            const before = cellOfTheChange(kind, headerBefore, "", cellId);
            const after = cellOfTheChange(kind, headerAfter, "", cellId);
            return new CellHeaderChanged(before, after);
        }
        case CELL_TEXT_CHANGED: {
            const fromCharacter = Number(attrs[FROM]);
            return new CellTextChanged(
                cellId,
                fromCharacter,
                attrs[TEXT_REMOVED] ?? "",
                attrs[TEXT_WRITTEN] ?? "",
            );
        }
        default:
            throw new Error(`No change is written as "${change}"`);
    }
}

export class ChangeMarkers implements AuthorDocChangeVisitor<ChangeMarker> {
    private readonly markerAttributes = new MarkerAttributes();

    visitCellAdded(cellAdded: CellAdded): ChangeMarker {
        const header = this.headerOf(cellAdded.cell);
        const headerAfter = prefixed(AFTER, header);
        const cellIndex = String(cellAdded.cellIndex);
        const marker = new ChangeMarker(CELL_ADDED, {
            [AT]: cellIndex,
            [KIND]: cellAdded.cell.kind,
            [TEXT]: cellAdded.cell.source,
            ...headerAfter,
        });
        return marker;
    }

    visitCellRemoved(cellRemoved: CellRemoved): ChangeMarker {
        const header = this.headerOf(cellRemoved.cell);
        const headerBefore = prefixed(BEFORE, header);
        const cellIndex = String(cellRemoved.cellIndex);
        const marker = new ChangeMarker(CELL_REMOVED, {
            [AT]: cellIndex,
            [KIND]: cellRemoved.cell.kind,
            [TEXT]: cellRemoved.cell.source,
            ...headerBefore,
        });
        return marker;
    }

    visitCellsMoved(cellsMoved: CellsMoved): ChangeMarker {
        const cellIdsBefore = cellsMoved.cellIdsBefore.join(CELL_IDS_SEPARATOR);
        const cellIdsAfter = cellsMoved.cellIdsAfter.join(CELL_IDS_SEPARATOR);
        const marker = new ChangeMarker(CELLS_MOVED, {
            [CELL_IDS_BEFORE]: cellIdsBefore,
            [CELL_IDS_AFTER]: cellIdsAfter,
        });
        return marker;
    }

    visitCellHeaderChanged(cellHeaderChanged: CellHeaderChanged): ChangeMarker {
        const before = this.headerOf(cellHeaderChanged.headerBefore);
        const after = this.headerOf(cellHeaderChanged.headerAfter);
        const headerBefore = prefixed(BEFORE, before);
        const headerAfter = prefixed(AFTER, after);
        const marker = new ChangeMarker(CELL_HEADER_CHANGED, {
            [KIND]: cellHeaderChanged.headerAfter.kind,
            ...headerBefore,
            ...headerAfter,
        });
        return marker;
    }

    visitCellTextChanged(cellTextChanged: CellTextChanged): ChangeMarker {
        const fromCharacter = String(cellTextChanged.fromCharacter);
        const marker = new ChangeMarker(CELL_TEXT_CHANGED, {
            [FROM]: fromCharacter,
            [TEXT_REMOVED]: cellTextChanged.textRemoved,
            [TEXT_WRITTEN]: cellTextChanged.textWritten,
        });
        return marker;
    }

    visitCellSuggestionChanged(
        cellSuggestionChanged: CellSuggestionChanged,
    ): ChangeMarker {
        throw new Error(
            `A suggestion cannot carry a change to the suggestion for cell ${cellSuggestionChanged.cellId}`,
        );
    }

    private headerOf(cell: Cell): Record<string, string> {
        const attributesOfTheKind = cell.accept(this.markerAttributes);
        const header = {
            ...attributesOfTheKind,
            ...(cell.folded ? { [FOLDED]: TRUE } : {}),
        };
        return header;
    }
}
