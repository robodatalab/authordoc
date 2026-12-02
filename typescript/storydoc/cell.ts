export function splitlines(text: string): string[] {
    const lines = text.split(/\r\n|[\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/);
    if (lines[lines.length - 1] === "") {
        lines.pop();
    }
    return lines;
}

/** One thing the document is made of, and what it says it is. */
export abstract class Cell {
    constructor(readonly uniqueId: string) {}

    abstract setFolded(folded: boolean): void;

    abstract getFolded(): boolean;

    abstract clone(): Cell;

    abstract serialize(): string;
}
