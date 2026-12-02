export const ATTRIBUTE_PATTERN = /([A-Za-z0-9][A-Za-z0-9_-]*)\s*=\s*"((?:[^"\\]|\\.)*)"/g;

export const MARKER =
    /^<!--\s*cell:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*(.*?)\s*-->\s*$/;

export const FOLDED = "folded";
export const TRUE = "true";

const UNIQUE_ID = "id";

const COMMENT_OPEN = "<!--";
const COMMENT_CLOSE = "-->";

const LINE_BREAK = /[\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/g;
const ESCAPE = /\\(?:u([0-9a-fA-F]{4})|(.))/g;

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
        .map(([name, value]) => ` ${name}="${escapeAttributeValue(value)}"`)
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
    const attributes = parseMarkerAttributes(text);
    delete attributes[UNIQUE_ID];
    delete attributes[FOLDED];
    return attributes;
}

export function deserializeUniqueId(text: string): string {
    const markerAttributes = parseMarkerAttributes(text);
    const uniqueId = markerAttributes[UNIQUE_ID] || crypto.randomUUID();
    return uniqueId;
}

export function deserializeFolded(text: string): boolean {
    const markerAttributes = parseMarkerAttributes(text);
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

function parseMarkerAttributes(text: string): Record<string, string> {
    const markerMatch = matchMarker(text);
    const serializedAttributes = markerMatch[2];
    const markerAttributes = parseAttributes(serializedAttributes);
    return markerAttributes;
}

export function splitComments(
    lines: string[],
    lineIndices: number[],
): [number, number][] {
    const ranges: [number, number][] = [];
    let contentLineIndices: number[] = [];
    let inComment = false;

    for (
        let position = 0;
        position < Math.min(lines.length, lineIndices.length);
        position += 1
    ) {
        const line = lines[position];
        const index = lineIndices[position];
        // A comment may open on one line and close on another, and one never
        // closed runs to the end, so a line is only known by what came above it.
        let lineHasComment = inComment;
        const contentParts: string[] = [];
        let remainingText = line;

        while (remainingText) {
            if (inComment) {
                const commentEnd = remainingText.indexOf(COMMENT_CLOSE);
                if (commentEnd < 0) {
                    break;
                }
                inComment = false;
                remainingText = remainingText.slice(commentEnd + COMMENT_CLOSE.length);
            } else {
                const commentStart = remainingText.indexOf(COMMENT_OPEN);
                if (commentStart < 0) {
                    contentParts.push(remainingText);
                    break;
                }
                contentParts.push(remainingText.slice(0, commentStart));
                lineHasComment = true;
                inComment = true;
                remainingText = remainingText.slice(commentStart + COMMENT_OPEN.length);
            }
        }

        // Prose standing beside a comment is still prose; only a line the comment
        // left nothing of is a comment line. A blank line the author wrote is not.
        if (lineHasComment && !contentParts.join("").trim()) {
            if (contentLineIndices.length > 0) {
                ranges.push([
                    contentLineIndices[0],
                    contentLineIndices[contentLineIndices.length - 1],
                ]);
                contentLineIndices = [];
            }
        } else {
            contentLineIndices.push(index);
        }
    }

    if (contentLineIndices.length > 0) {
        ranges.push([contentLineIndices[0], contentLineIndices[contentLineIndices.length - 1]]);
    }

    return ranges;
}

export function parseAttributes(text: string): Record<string, string> {
    return Object.fromEntries(
        Array.from(text.matchAll(ATTRIBUTE_PATTERN), ([, name, value]) => [
            name,
            unescapeAttributeValue(value),
        ]),
    );
}

export function escapeAttributeValue(value: string): string {
    return value
        .replace(/\\/g, "\\\\")
        .replace(/"/g, '\\"')
        .replace(/\n/g, "\\n")
        .replace(/-->/g, "--\\>")
        .replace(LINE_BREAK, escapeLineBreak);
}

function escapeLineBreak(lineBreak: string): string {
    const code = lineBreak.charCodeAt(0);
    const hexCode = code.toString(16);
    const paddedHexCode = hexCode.padStart(4, "0");
    return `\\u${paddedHexCode}`;
}

function unescapeAttributeValue(value: string): string {
    const unescapedValue = value.replace(ESCAPE, unescapeCharacter);
    return unescapedValue;
}

function unescapeCharacter(
    _: string,
    hexCode: string | undefined,
    escaped: string,
): string {
    if (hexCode !== undefined) {
        const code = parseInt(hexCode, 16);
        const character = String.fromCharCode(code);
        return character;
    }
    if (escaped === "n") {
        return "\n";
    }
    return escaped;
}
