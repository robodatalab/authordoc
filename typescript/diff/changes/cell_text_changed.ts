import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import { Document } from "../../storydoc/storydoc";
import { ChangeMarker } from "../../storydoc/suggestion";

export const CELL_TEXT_CHANGED = "text";

const FROM = "from";
const TEXT_REMOVED = "removed";
const TEXT_WRITTEN = "written";

export class CellTextChanged implements AuthorDocChange {
    constructor(
        readonly cellId: string,
        readonly fromCharacter: number,
        readonly textRemoved: string,
        readonly textWritten: string,
    ) {}

    static between(
        cellId: string,
        textBefore: string,
        textAfter: string,
    ): CellTextChanged {
        let charactersSameAtTheStart = 0;
        while (
            charactersSameAtTheStart < textBefore.length &&
            charactersSameAtTheStart < textAfter.length &&
            textBefore[charactersSameAtTheStart] ===
                textAfter[charactersSameAtTheStart]
        ) {
            charactersSameAtTheStart += 1;
        }
        let charactersSameAtTheEnd = 0;
        while (
            charactersSameAtTheEnd <
                textBefore.length - charactersSameAtTheStart &&
            charactersSameAtTheEnd <
                textAfter.length - charactersSameAtTheStart &&
            textBefore[textBefore.length - 1 - charactersSameAtTheEnd] ===
                textAfter[textAfter.length - 1 - charactersSameAtTheEnd]
        ) {
            charactersSameAtTheEnd += 1;
        }
        const textRemoved = textBefore.slice(
            charactersSameAtTheStart,
            textBefore.length - charactersSameAtTheEnd,
        );
        const textWritten = textAfter.slice(
            charactersSameAtTheStart,
            textAfter.length - charactersSameAtTheEnd,
        );
        return new CellTextChanged(
            cellId,
            charactersSameAtTheStart,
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
        const textAhead = textBefore.slice(0, this.fromCharacter);
        const textBehind = textBefore.slice(
            this.fromCharacter + this.textRemoved.length,
        );
        return textAhead + this.textWritten + textBehind;
    }

    apply(doc: Document): Document {
        const cells = doc.cells.map((cell) => {
            if (cell.uniqueId !== this.cellId) {
                return cell;
            }
            const textAfter = this.textAfter(cell.source);
            const rewritten = cell.withSource(textAfter);
            return rewritten;
        });
        const applied = Document.fromCells(cells, doc.path, doc.suggestions);
        return applied;
    }

    serialize(): string {
        const fromCharacter = String(this.fromCharacter);
        const changeMarker = new ChangeMarker(CELL_TEXT_CHANGED, {
            [FROM]: fromCharacter,
            [TEXT_REMOVED]: this.textRemoved,
            [TEXT_WRITTEN]: this.textWritten,
        });
        const text = changeMarker.serialize();
        return text;
    }

    static deserialize(text: string, cellId: string): CellTextChanged {
        const changeMarker = ChangeMarker.deserialize(text);
        const attributes = changeMarker.attributes;
        const fromCharacter = Number(attributes[FROM]);
        const textRemoved = attributes[TEXT_REMOVED] ?? "";
        const textWritten = attributes[TEXT_WRITTEN] ?? "";
        const change = new CellTextChanged(
            cellId,
            fromCharacter,
            textRemoved,
            textWritten,
        );
        return change;
    }
}
