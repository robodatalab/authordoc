import { writtenAttributeValue } from "../parser/written_attributes";

export class ChangeMarker {
    constructor(
        readonly change: string,
        readonly attributes: Readonly<Record<string, string>>,
    ) {}

    toString(): string {
        const said = Object.entries(this.attributes)
            .map(([name, value]) => ` ${name}="${writtenAttributeValue(value)}"`)
            .join("");
        const marker = `<!-- change: ${this.change}${said} -->`;
        return marker;
    }
}

export class Suggestion {
    constructor(
        readonly cellId: string,
        readonly changeMarkers: readonly ChangeMarker[],
    ) {}

    lines(): string[] {
        const cellIdWritten = writtenAttributeValue(this.cellId);
        const marker = `<!-- suggestion: id="${cellIdWritten}" -->`;
        const changesWritten = this.changeMarkers.map((changeMarker) => changeMarker.toString());
        const lines = [marker, ...changesWritten];
        return lines;
    }

    toString(): string {
        const lines = this.lines();
        const text = [...lines, ""].join("\n");
        return text;
    }
}
