import type { AuthorDocChange } from "../author_doc_change";
import type { AuthorDocChangeVisitor } from "../author_doc_change_visitor";
import type { Cell } from "../cells/cell";
import type { Suggestion } from "../suggestion";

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

    applyToCells(cells: readonly Cell[]): Cell[] {
        return [...cells];
    }

    applyToSuggestions(suggestions: readonly Suggestion[]): Suggestion[] {
        const otherSuggestions = suggestions.filter(
            (suggestion) => suggestion.cellId !== this.cellId,
        );
        const suggestionAfter = this.suggestionAfter;
        if (suggestionAfter === undefined) {
            return otherSuggestions;
        }
        const theCellHadASuggestion = suggestions.some(
            (suggestion) => suggestion.cellId === this.cellId,
        );
        if (!theCellHadASuggestion) {
            return [...otherSuggestions, suggestionAfter];
        }
        return suggestions.map((suggestion) =>
            suggestion.cellId === this.cellId ? suggestionAfter : suggestion,
        );
    }
}
