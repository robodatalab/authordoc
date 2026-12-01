import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Document } from "../../storydoc/storydoc";
import type { Suggestion } from "../../storydoc/suggestion";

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
            const withoutTheSuggestion = doc.withoutSuggestion(this.cellId);
            return withoutTheSuggestion;
        }
        const withTheSuggestion = doc.withSuggestion(suggestionAfter);
        return withTheSuggestion;
    }
}
