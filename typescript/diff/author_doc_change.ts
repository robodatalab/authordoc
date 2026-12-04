import type { AuthorDocChangeVisitor } from "./author_doc_change_visitor";
import type { Document } from "../storydoc/storydoc";

export interface AuthorDocChange {
    accept<Result>(visitor: AuthorDocChangeVisitor<Result>): Result;
    invert(): AuthorDocChange;
    apply(doc: Document): Document;
    serialize(): string;
}
