export function splitlines(text: string): string[] {
    const lines = text.split(/\r\n|[\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/);
    if (lines[lines.length - 1] === "") {
        lines.pop();
    }
    return lines;
}

function deepCopy<Value>(value: Value): Value {
    if (value === null || typeof value !== "object") {
        return value;
    }
    const isFrozen = Object.isFrozen(value);
    if (Array.isArray(value)) {
        const copiedItems = value.map((item) => deepCopy(item));
        const copiedArray = isFrozen ? Object.freeze(copiedItems) : copiedItems;
        return copiedArray as Value;
    }
    const prototype = Object.getPrototypeOf(value);
    const copiedObject = Object.create(prototype);
    for (const [name, propertyValue] of Object.entries(value)) {
        copiedObject[name] = deepCopy(propertyValue);
    }
    const copiedValue = isFrozen ? Object.freeze(copiedObject) : copiedObject;
    return copiedValue;
}

/** One thing the document is made of, and what it says it is. */
export abstract class Cell {
    constructor(readonly uniqueId: string) {}

    abstract setFolded(folded: boolean): void;

    abstract getFolded(): boolean;

    clone(): this {
        const clonedCell = deepCopy(this);
        return clonedCell;
    }

    abstract serialize(): string;
}
