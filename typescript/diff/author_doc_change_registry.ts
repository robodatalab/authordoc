import type { AuthorDocChange } from "./author_doc_change";

interface AuthorDocChangeType {
    deserialize(text: string): AuthorDocChange;
}

const REGISTERED_CHANGE_TYPES: AuthorDocChangeType[] = [];

export function register(changeType: AuthorDocChangeType, _context: ClassDecoratorContext): void {
    REGISTERED_CHANGE_TYPES.push(changeType);
}

export function registeredChangeTypes(): AuthorDocChangeType[] {
    const changeTypes = [...REGISTERED_CHANGE_TYPES];
    return changeTypes;
}
