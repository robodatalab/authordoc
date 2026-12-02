import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
    deserializeUniqueId,
    serializeCell,
} from "./parser";

const SUGGESTION = "suggestion";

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

interface CellType {
    deserializeImpl(text: string): Cell;
}

/** One thing the document is made of, and what it says it is. */
export abstract class Cell {
    private _textBeforeSuggestion: string | null = null;

    constructor(readonly uniqueId: string) {}

    abstract setFolded(folded: boolean): void;

    abstract getFolded(): boolean;

    startSuggestion(): void {
        if (this._textBeforeSuggestion === null) {
            this._textBeforeSuggestion = this.serializeImpl();
        }
    }

    hasSuggestion(): boolean {
        return this._textBeforeSuggestion !== null;
    }

    acceptSuggestion(): void {
        this._textBeforeSuggestion = null;
    }

    rejectSuggestion(): void {
        if (this._textBeforeSuggestion === null) {
            return;
        }
        const cellType = this.constructor as unknown as CellType;
        const cellBeforeSuggestion = cellType.deserializeImpl(this._textBeforeSuggestion);
        Object.assign(this, cellBeforeSuggestion);
    }

    clone(): this {
        const clonedCell = deepCopy(this);
        return clonedCell;
    }

    serialize(): string {
        const cellText = this.serializeImpl();
        const text = Cell.serializeSuggestion(cellText, this._textBeforeSuggestion);
        return text;
    }

    static deserialize<CellKind extends Cell>(
        this: abstract new (...args: never[]) => CellKind,
        text: string,
    ): CellKind {
        const textBeforeSuggestion = Cell.deserializeSuggestion(text);
        const cellText = Cell.serializeSuggestion(text, null);
        const cellType = this as unknown as CellType;
        const deserializedCell = cellType.deserializeImpl(cellText) as CellKind;
        deserializedCell._textBeforeSuggestion = textBeforeSuggestion;
        return deserializedCell;
    }

    protected abstract serializeImpl(): string;

    private static serializeSuggestion(
        cellText: string,
        textBeforeSuggestion: string | null,
    ): string {
        const lines = cellText.split("\n");
        const marker = lines[0];
        const bodyLines = lines.slice(1);
        const kind = deserializeKind(marker);
        const uniqueId = deserializeUniqueId(marker);
        const attributes = deserializeAttributes(marker);
        const folded = deserializeFolded(marker);
        delete attributes[SUGGESTION];
        if (textBeforeSuggestion !== null) {
            attributes[SUGGESTION] = textBeforeSuggestion;
        }
        const markerWithSuggestion = serializeCell(kind, uniqueId, attributes, folded, "");
        const text = [markerWithSuggestion, ...bodyLines].join("\n");
        return text;
    }

    private static deserializeSuggestion(cellText: string): string | null {
        const attributes = deserializeAttributes(cellText);
        const textBeforeSuggestion = attributes[SUGGESTION] ?? null;
        return textBeforeSuggestion;
    }
}
