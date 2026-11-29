import type { AuthorDocChangeVisitor } from "./author_doc_change_visitor";
import type { Cell } from "./cells/cell";
import type { Suggestion } from "./suggestion";

export interface AuthorDocChange {
    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result;
    invert(): AuthorDocChange;
    applyToCells(cells: readonly Cell[]): Cell[];
    applyToSuggestions(suggestions: readonly Suggestion[]): Suggestion[];
}
