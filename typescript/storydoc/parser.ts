export const WRITTEN_ATTRIBUTE = /([A-Za-z0-9][A-Za-z0-9_-]*)\s*=\s*"((?:[^"\\]|\\.)*)"/g;

export const MARKER =
    /^<!--\s*cell:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*(.*?)\s*-->\s*$/;
export const SUGGESTION_MARKER = /^<!--\s*suggestion:\s*(.*?)\s*-->\s*$/;
export const CHANGE_MARKER = /^<!--\s*change:\s*([a-z]+)\s*(.*?)\s*-->\s*$/;

export const FOLDED = "folded";
export const TRUE = "true";

const UNIQUE_ID = "id";

const COMMENT_OPEN = "<!--";
const COMMENT_CLOSE = "-->";

export function serializeCell(
    kind: string,
    uniqueId: string,
    attributes: Readonly<Record<string, string>>,
    folded: boolean,
    source: string,
): string {
    const foldedAttributes = folded ? { [FOLDED]: TRUE } : {};
    const markerAttributes = {
        [UNIQUE_ID]: uniqueId,
        ...attributes,
        ...foldedAttributes,
    };
    const serializedAttributes = Object.entries(markerAttributes)
        .map(([name, value]) => ` ${name}="${writtenAttributeValue(value)}"`)
        .join("");
    const marker = `<!-- cell: ${kind}${serializedAttributes} -->`;
    if (source === "") {
        return marker;
    }
    const text = [marker, "", source].join("\n");
    return text;
}

export function deserializeKind(text: string): string {
    const markerMatch = matchMarker(text);
    const kind = markerMatch[1];
    return kind;
}

export function deserializeAttributes(text: string): Record<string, string> {
    const attributes = markerAttributesIn(text);
    delete attributes[UNIQUE_ID];
    delete attributes[FOLDED];
    return attributes;
}

export function deserializeUniqueId(text: string): string {
    const markerAttributes = markerAttributesIn(text);
    const uniqueId = markerAttributes[UNIQUE_ID] || crypto.randomUUID();
    return uniqueId;
}

export function deserializeFolded(text: string): boolean {
    const markerAttributes = markerAttributesIn(text);
    const folded = markerAttributes[FOLDED] === TRUE;
    return folded;
}

export function deserializeSource(text: string): string {
    const lines = text.split("\n");
    const bodyLines = lines.slice(1);
    const body = bodyLines.join("\n");
    const source = body.replace(/^\n+|\n+$/g, "");
    return source;
}

function matchMarker(text: string): RegExpExecArray {
    const lines = text.split("\n");
    const marker = lines[0];
    const markerMatch = MARKER.exec(marker);
    if (markerMatch === null) {
        throw new Error(`No cell is written as "${marker}"`);
    }
    return markerMatch;
}

function markerAttributesIn(text: string): Record<string, string> {
    const markerMatch = matchMarker(text);
    const serializedAttributes = markerMatch[2];
    const markerAttributes = attributesIn(serializedAttributes);
    return markerAttributes;
}

export function splitComments(
    lines: string[],
    lineIndices: number[],
): [number, number][] {
    const ranges: [number, number][] = [];
    let keptIndices: number[] = [];
    let inside = false;

    for (
        let zipped = 0;
        zipped < Math.min(lines.length, lineIndices.length);
        zipped += 1
    ) {
        const line = lines[zipped];
        const index = lineIndices[zipped];
        // A comment may open on one line and close on another, and one never
        // closed runs to the end, so a line is only known by what came above it.
        let commented = inside;
        const remainder: string[] = [];
        let rest = line;

        while (rest) {
            if (inside) {
                const close = rest.indexOf(COMMENT_CLOSE);
                if (close < 0) {
                    break;
                }
                inside = false;
                rest = rest.slice(close + COMMENT_CLOSE.length);
            } else {
                const opened = rest.indexOf(COMMENT_OPEN);
                if (opened < 0) {
                    remainder.push(rest);
                    break;
                }
                remainder.push(rest.slice(0, opened));
                commented = true;
                inside = true;
                rest = rest.slice(opened + COMMENT_OPEN.length);
            }
        }

        // Prose standing beside a comment is still prose; only a line the comment
        // left nothing of is a comment line. A blank line the author wrote is not.
        if (commented && !remainder.join("").trim()) {
            if (keptIndices.length > 0) {
                ranges.push([
                    keptIndices[0],
                    keptIndices[keptIndices.length - 1],
                ]);
                keptIndices = [];
            }
        } else {
            keptIndices.push(index);
        }
    }

    if (keptIndices.length > 0) {
        ranges.push([keptIndices[0], keptIndices[keptIndices.length - 1]]);
    }

    return ranges;
}

export function attributesIn(text: string): Record<string, string> {
    return Object.fromEntries(
        Array.from(text.matchAll(WRITTEN_ATTRIBUTE), ([, name, value]) => [
            name,
            unescaped(value),
        ]),
    );
}

export function writtenAttributeValue(value: string): string {
    return value
        .replace(/\\/g, "\\\\")
        .replace(/"/g, '\\"')
        .replace(/\n/g, "\\n");
}

function unescaped(value: string): string {
    return value.replace(/\\(.)/g, (_, escaped: string) =>
        escaped === "n" ? "\n" : escaped,
    );
}
