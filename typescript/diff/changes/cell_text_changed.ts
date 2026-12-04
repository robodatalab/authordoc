import type { AuthorDocChange } from "../author_doc_change";
import { register } from "../author_doc_change_registry";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeSource,
    serializeCell,
} from "../../storydoc/parser";
import { Document } from "../../storydoc/storydoc";

const CELL_TEXT_CHANGED = "cell_text_changed";

const CHANGE = "change";
const CELL_ID = "cell_id";
const FROM_CHARACTER = "from_character";
const TEXT_REMOVED = "text_removed";
const TEXT_WRITTEN = "text_written";

@register
export class CellTextChanged implements AuthorDocChange {
    constructor(
        readonly cellId: string,
        readonly fromCharacter: number,
        readonly textRemoved: string,
        readonly textWritten: string,
    ) {}

    static fromTexts(
        cellId: string,
        textBefore: string,
        textAfter: string,
    ): CellTextChanged {
        let commonPrefixLength = 0;
        while (
            commonPrefixLength < textBefore.length &&
            commonPrefixLength < textAfter.length &&
            textBefore[commonPrefixLength] ===
                textAfter[commonPrefixLength]
        ) {
            commonPrefixLength += 1;
        }
        let commonSuffixLength = 0;
        while (
            commonSuffixLength <
                textBefore.length - commonPrefixLength &&
            commonSuffixLength <
                textAfter.length - commonPrefixLength &&
            textBefore[textBefore.length - 1 - commonSuffixLength] ===
                textAfter[textAfter.length - 1 - commonSuffixLength]
        ) {
            commonSuffixLength += 1;
        }
        const textRemoved = textBefore.slice(
            commonPrefixLength,
            textBefore.length - commonSuffixLength,
        );
        const textWritten = textAfter.slice(
            commonPrefixLength,
            textAfter.length - commonSuffixLength,
        );
        return new CellTextChanged(
            cellId,
            commonPrefixLength,
            textRemoved,
            textWritten,
        );
    }

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellTextChanged(this);
    }

    invert(): CellTextChanged {
        return new CellTextChanged(
            this.cellId,
            this.fromCharacter,
            this.textWritten,
            this.textRemoved,
        );
    }

    textAfter(textBefore: string): string {
        const prefix = textBefore.slice(0, this.fromCharacter);
        const suffix = textBefore.slice(
            this.fromCharacter + this.textRemoved.length,
        );
        return prefix + this.textWritten + suffix;
    }

    apply(doc: Document): Document {
        const cells = doc.cells.flatMap((cell) => {
            if (cell.uniqueId !== this.cellId) {
                return [cell];
            }
            const cellText = cell.serialize();
            const textBefore = deserializeSource(cellText);
            const textAfter = this.textAfter(textBefore);
            const kind = deserializeKind(cellText);
            const attributes = deserializeAttributes(cellText);
            const folded = deserializeFolded(cellText);
            const updatedCellText = serializeCell(kind, cell.uniqueId, attributes, folded, textAfter);
            const updatedCellDocument = Document.deserialize(updatedCellText);
            const updatedCells = updatedCellDocument.cells;
            return updatedCells;
        });
        const updatedDocument = Document.fromCells(cells, doc.path);
        return updatedDocument;
    }

    serialize(): string {
        const fields = {
            [CHANGE]: CELL_TEXT_CHANGED,
            [CELL_ID]: this.cellId,
            [FROM_CHARACTER]: this.fromCharacter,
            [TEXT_REMOVED]: this.textRemoved,
            [TEXT_WRITTEN]: this.textWritten,
        };
        const text = JSON.stringify(fields);
        return text;
    }

    static deserialize(text: string): CellTextChanged {
        const fields = JSON.parse(text);
        if (fields === null || typeof fields !== "object") {
            throw new Error(`No "${CELL_TEXT_CHANGED}" change is written as ${text}`);
        }
        const changeKind = fields[CHANGE];
        const cellId = fields[CELL_ID];
        const fromCharacter = fields[FROM_CHARACTER];
        const textRemoved = fields[TEXT_REMOVED];
        const textWritten = fields[TEXT_WRITTEN];
        const isCellTextChanged =
            changeKind === CELL_TEXT_CHANGED &&
            typeof cellId === "string" &&
            Number.isInteger(fromCharacter) &&
            typeof textRemoved === "string" &&
            typeof textWritten === "string";
        if (!isCellTextChanged) {
            throw new Error(`No "${CELL_TEXT_CHANGED}" change is written as ${text}`);
        }
        const change = new CellTextChanged(cellId, fromCharacter, textRemoved, textWritten);
        return change;
    }
}
