import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Document } from "../../storydoc/storydoc";
import { ChangeMarker, Suggestion } from "../../storydoc/suggestion";

export const CELL_SUGGESTION_CHANGED = "suggestion";

const SUGGESTION_BEFORE = "before";
const SUGGESTION_AFTER = "after";

export class CellSuggestionChanged implements AuthorDocChange {
    constructor(
        readonly cellId: string,
        readonly suggestionBefore: Suggestion | undefined,
        readonly suggestionAfter: Suggestion | undefined,
    ) {}

    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result {
        return visitor.visitCellSuggestionChanged(this);
    }

    invert(): CellSuggestionChanged {
        return new CellSuggestionChanged(
            this.cellId,
            this.suggestionAfter,
            this.suggestionBefore,
        );
    }

    apply(doc: Document): Document {
        const suggestionAfter = this.suggestionAfter;
        if (suggestionAfter === undefined) {
            const updatedDocument = doc.withoutSuggestion(this.cellId);
            return updatedDocument;
        }
        const updatedDocument = doc.clone();
        updatedDocument.setSuggestion(suggestionAfter);
        return updatedDocument;
    }

    serialize(): string {
        const attributes: Record<string, string> = {};
        if (this.suggestionBefore !== undefined) {
            const serializedBefore = this.suggestionBefore.serialize();
            attributes[SUGGESTION_BEFORE] = serializedBefore;
        }
        if (this.suggestionAfter !== undefined) {
            const serializedAfter = this.suggestionAfter.serialize();
            attributes[SUGGESTION_AFTER] = serializedAfter;
        }
        const changeMarker = new ChangeMarker(
            CELL_SUGGESTION_CHANGED,
            attributes,
        );
        const text = changeMarker.serialize();
        return text;
    }

    static deserialize(text: string, cellId: string): CellSuggestionChanged {
        const changeMarker = ChangeMarker.deserialize(text);
        const attributes = changeMarker.attributes;
        const serializedBefore = attributes[SUGGESTION_BEFORE];
        const serializedAfter = attributes[SUGGESTION_AFTER];
        let suggestionBefore: Suggestion | undefined = undefined;
        if (serializedBefore !== undefined) {
            suggestionBefore = Suggestion.deserialize(serializedBefore);
        }
        let suggestionAfter: Suggestion | undefined = undefined;
        if (serializedAfter !== undefined) {
            suggestionAfter = Suggestion.deserialize(serializedAfter);
        }
        const change = new CellSuggestionChanged(
            cellId,
            suggestionBefore,
            suggestionAfter,
        );
        return change;
    }
}
