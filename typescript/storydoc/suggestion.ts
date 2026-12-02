import {
    CHANGE_MARKER,
    SUGGESTION_MARKER,
    attributesIn,
    writtenAttributeValue,
} from "./parser";

const CELL_ID = "id";

export class ChangeMarker {
    constructor(
        readonly change: string,
        readonly attributes: Readonly<Record<string, string>>,
    ) {}

    serialize(): string {
        const said = Object.entries(this.attributes)
            .map(([name, value]) => ` ${name}="${writtenAttributeValue(value)}"`)
            .join("");
        const marker = `<!-- change: ${this.change}${said} -->`;
        return marker;
    }

    static deserialize(text: string): ChangeMarker {
        const changeMarkerMatch = CHANGE_MARKER.exec(text);
        if (changeMarkerMatch === null) {
            throw new Error(`No change marker is written as "${text}"`);
        }
        const change = changeMarkerMatch[1];
        const serializedAttributes = changeMarkerMatch[2];
        const attributes = attributesIn(serializedAttributes);
        const changeMarker = new ChangeMarker(change, attributes);
        return changeMarker;
    }

    toString(): string {
        const marker = this.serialize();
        return marker;
    }
}

export class Suggestion {
    constructor(
        readonly cellId: string,
        readonly changeMarkers: readonly ChangeMarker[],
    ) {}

    serialize(): string {
        const cellIdWritten = writtenAttributeValue(this.cellId);
        const marker = `<!-- suggestion: ${CELL_ID}="${cellIdWritten}" -->`;
        const changesWritten = this.changeMarkers.map((changeMarker) => changeMarker.serialize());
        const text = [marker, ...changesWritten].join("\n");
        return text;
    }

    static deserialize(text: string): Suggestion {
        const lines = text.split("\n");
        const marker = lines[0];
        const suggestionMarkerMatch = SUGGESTION_MARKER.exec(marker);
        if (suggestionMarkerMatch === null) {
            throw new Error(`No suggestion marker is written as "${marker}"`);
        }
        const serializedAttributes = suggestionMarkerMatch[1];
        const attributes = attributesIn(serializedAttributes);
        const cellId = attributes[CELL_ID] ?? "";
        const changeLines = lines.slice(1);
        const changeMarkers = changeLines.map((line) => ChangeMarker.deserialize(line));
        const suggestion = new Suggestion(cellId, changeMarkers);
        return suggestion;
    }

    toString(): string {
        const serialized = this.serialize();
        const text = `${serialized}\n`;
        return text;
    }
}
