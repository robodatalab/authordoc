import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../../storydoc/cell";
import { MARKDOWN } from "../../storydoc/cells/markdown_cell";
import {
    FOLDED,
    TRUE,
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    serializeCell,
} from "../../storydoc/parser";
import { Document } from "../../storydoc/storydoc";
import { ChangeMarker } from "../../storydoc/suggestion";

export const CELL_HEADER_CHANGED = "header";

const KIND = "kind";
const BEFORE = "before-";
const AFTER = "after-";

export class CellHeaderChanged implements AuthorDocChange {
    constructor(
        readonly headerBefore: Cell,
        readonly headerAfter: Cell,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellHeaderChanged(this);
    }

    invert(): CellHeaderChanged {
        return new CellHeaderChanged(this.headerAfter, this.headerBefore);
    }

    apply(doc: Document): Document {
        const cells = doc.cells.flatMap((cell) => {
            if (cell.uniqueId !== this.headerAfter.uniqueId) {
                return [cell];
            }
            const cellText = cell.serialize();
            const source = deserializeSource(cellText);
            const headerText = this.headerAfter.serialize();
            const kind = deserializeKind(headerText);
            const attributes = deserializeAttributes(headerText);
            const folded = deserializeFolded(headerText);
            const updatedCellText = serializeCell(kind, cell.uniqueId, attributes, folded, source);
            const updatedCellDocument = Document.deserialize(updatedCellText);
            const updatedCells = updatedCellDocument.cells;
            return updatedCells;
        });
        const updatedDocument = Document.fromCells(cells, doc.path, doc.suggestions);
        return updatedDocument;
    }

    serialize(): string {
        const textBefore = this.headerBefore.serialize();
        const textAfter = this.headerAfter.serialize();
        const kind = deserializeKind(textAfter);
        const attributesBefore = deserializeAttributes(textBefore);
        const foldedBefore = deserializeFolded(textBefore);
        if (foldedBefore) {
            attributesBefore[FOLDED] = TRUE;
        }
        const attributesAfter = deserializeAttributes(textAfter);
        const foldedAfter = deserializeFolded(textAfter);
        if (foldedAfter) {
            attributesAfter[FOLDED] = TRUE;
        }
        const entriesBefore = Object.entries(attributesBefore).map(
            ([name, value]) => [`${BEFORE}${name}`, value],
        );
        const entriesAfter = Object.entries(attributesAfter).map(
            ([name, value]) => [`${AFTER}${name}`, value],
        );
        const prefixedAttributesBefore = Object.fromEntries(entriesBefore);
        const prefixedAttributesAfter = Object.fromEntries(entriesAfter);
        const changeMarker = new ChangeMarker(CELL_HEADER_CHANGED, {
            [KIND]: kind,
            ...prefixedAttributesBefore,
            ...prefixedAttributesAfter,
        });
        const text = changeMarker.serialize();
        return text;
    }

    static deserialize(text: string, cellId: string): CellHeaderChanged {
        const changeMarker = ChangeMarker.deserialize(text);
        const attributes = changeMarker.attributes;
        const kind = attributes[KIND] ?? MARKDOWN;
        const headers: Cell[] = [];
        for (const prefix of [BEFORE, AFTER]) {
            const headerEntries = Object.entries(attributes).flatMap(
                ([name, value]) =>
                    name.startsWith(prefix)
                        ? [[name.slice(prefix.length), value]]
                        : [],
            );
            const header: Record<string, string> =
                Object.fromEntries(headerEntries);
            const folded = header[FOLDED] === TRUE;
            delete header[FOLDED];
            const cellText = serializeCell(kind, cellId, header, folded, "");
            const document = Document.deserialize(cellText);
            const documentCells = document.cells;
            headers.push(documentCells[0]);
        }
        const change = new CellHeaderChanged(headers[0], headers[1]);
        return change;
    }
}
