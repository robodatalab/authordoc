import type { Cell } from "../storydoc/cell";
import { MARKDOWN, MarkdownCell } from "../storydoc/cells/markdown_cell";
import { CHAPTER, ChapterCell } from "../storydoc/cells/chapter_cell";
import { CHARACTER, CharacterCell } from "../storydoc/cells/character_cell";
import { PART, PartCell } from "../storydoc/cells/part_cell";
import { PLACE, PlaceCell } from "../storydoc/cells/place_cell";
import { DIVIDER, DividerCell } from "../storydoc/cells/divider_cell";
import { TITLE_PAGE, TitlePageCell } from "../storydoc/cells/title_page_cell";
import { IMAGE, ImageCell } from "../storydoc/cells/image_cell";
import {
    TABLE_OF_CONTENTS,
    TableOfContentsCell,
} from "../storydoc/cells/table_of_contents_cell";
import { DISCLAIMER, DisclaimerCell } from "../storydoc/cells/disclaimer_cell";
import { ABOUT, AboutCell } from "../storydoc/cells/about_cell";
import { BLURB, BlurbCell } from "../storydoc/cells/blurb_cell";
import { NOTE, NoteCell } from "../storydoc/cells/note_cell";
import { RECAP, RecapCell } from "../storydoc/cells/recap_cell";
import {
    SALIENT_CONCEPT,
    SalientConceptCell,
    SalientConceptReference,
} from "../storydoc/cells/salient_concept_cell";
import { PLOT, PlotCell, PlotEdge, PlotNode } from "../storydoc/cells/plot_cell";
import { StoryWordRange } from "../storydoc/cells/story_word_range";
import { UnknownCell } from "../storydoc/cells/unknown_cell";
import {
    AUTHOR,
    COVER_DESIGNER,
    DATE,
    DOCUMENTS,
    FOLDED,
    FULL_PAGE,
    ISBN,
    KDP,
    LANGUAGE,
    NO,
    CHARACTER_CONCEPTS,
    PLACE_PARENT,
    PLOT_CHARACTERS,
    PLOT_CONCEPTS,
    PLOT_EDGES,
    PLOT_NODES,
    PORTRAIT,
    PUBLISHER,
    SALIENT_CONCEPT_REFERENCES,
    SRC,
    SUBSTACK,
    SUBTITLE,
    TITLE,
    TRUE,
    UNIQUE_ID,
    VERSION,
    WEBSITE,
} from "./marker_attributes";
import { attributesIn, writtenAttributeValue } from "./written_attributes";
import { ChangeMarker, Suggestion } from "../storydoc/suggestion";

const MARKER = /^<!--\s*cell:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*(.*?)\s*-->\s*$/;

const SUGGESTION_MARKER = /^<!--\s*suggestion:\s*(.*?)\s*-->\s*$/;

const CHANGE_MARKER = /^<!--\s*change:\s*([a-z]+)\s*(.*?)\s*-->\s*$/;

const SALIENT_CONCEPT_REFERENCE = /^\s*(?:([^:\s]+):)?([^:\s]+):(\d+)-(\d+)\s*$/;

const PLOT_NODE = /^\s*([^:\s]+):([^:\s]+):(\d+)-(\d+)\s*$/;
const PLOT_EDGE = /^\s*([^:\s]+):([^>\s]+)>(\S+)\s*$/;

const COMMENT_OPEN = "<!--";
const COMMENT_CLOSE = "-->";

export function parse(text: string): Cell[] {
    const cells: Cell[] = [];
    let kind: string = MARKDOWN;
    let attrs: Record<string, string> = {};
    let body: string[] = [];
    let first = 0;
    let uniqueId = "";
    let folded = false;
    let opened = false;

    function close(): void {
        // `serialize` strips blank lines off both ends of a cell's text, so
        // the lines it occupies are the ones between the outermost non-blank ones.
        const written = body.flatMap((line, i) => (line !== "" ? [i] : []));
        const source = body.join("\n").replace(/^\n+|\n+$/g, "");
        // A marker opens a cell, so the run of text above the first one belongs
        // to no cell and is dropped — as the editor's reader drops it.
        if (opened) {
            const at: [number, number] | null =
                written.length > 0
                    ? [first + written[0], first + written[written.length - 1]]
                    : null;
            const cell = cellFromMarker(
                kind,
                { ...attrs },
                source,
                folded,
                at,
                uniqueId,
            );
            cells.push(cell);
        }
    }

    // Split on "\n" alone, as the editor's reader does: a form feed or a
    // U+2028 is a character the author wrote, not a line the document has.
    for (const [index, line] of text.split("\n").entries()) {
        if (SUGGESTION_MARKER.test(line)) {
            close();
            opened = false;
            body = [];
            continue;
        }
        const marker = MARKER.exec(line);
        if (!marker) {
            body.push(line);
            continue;
        }
        close();
        opened = true;
        kind = marker[1];
        attrs = attributesIn(marker[2]);
        uniqueId = attrs[UNIQUE_ID] || crypto.randomUUID();
        folded = attrs[FOLDED] === TRUE;
        delete attrs[UNIQUE_ID];
        delete attrs[FOLDED];
        body = [];
        first = index + 1;
    }
    close();
    return cells;
}

export function parseSuggestions(text: string): Suggestion[] {
    const suggestions: Suggestion[] = [];
    let cellId: string | null = null;
    let changeMarkers: ChangeMarker[] = [];

    function close(): void {
        if (cellId !== null) {
            const suggestion = new Suggestion(cellId, changeMarkers);
            suggestions.push(suggestion);
        }
        cellId = null;
        changeMarkers = [];
    }

    for (const line of text.split("\n")) {
        const suggestionMarker = SUGGESTION_MARKER.exec(line);
        if (suggestionMarker) {
            close();
            const attrs = attributesIn(suggestionMarker[1]);
            cellId = attrs[UNIQUE_ID] ?? "";
            continue;
        }
        const changeMarkerRead = CHANGE_MARKER.exec(line);
        if (changeMarkerRead && cellId !== null) {
            const attrs = attributesIn(changeMarkerRead[2]);
            const changeMarker = new ChangeMarker(changeMarkerRead[1], attrs);
            changeMarkers.push(changeMarker);
            continue;
        }
        if (line.trim() !== "") {
            close();
        }
    }
    close();
    return suggestions;
}

export function serialize(
    cells: readonly Cell[],
    suggestions: readonly Suggestion[],
): string {
    const out: string[] = [];
    for (const cell of cells) {
        const marker = markerFor(cell);
        out.push(marker);
        out.push("");
        if (cell.source) {
            out.push(cell.source);
            out.push("");
        }
        const suggestion = suggestions.find(
            (held) => held.cellId === cell.uniqueId,
        );
        if (suggestion !== undefined) {
            const suggestionLines = suggestion.lines();
            out.push(...suggestionLines);
            out.push("");
        }
    }
    const cellIds = cells.map((cell) => cell.uniqueId);
    const suggestionsForNoCell = suggestions.filter(
        (suggestion) => !cellIds.includes(suggestion.cellId),
    );
    for (const suggestion of suggestionsForNoCell) {
        const suggestionLines = suggestion.lines();
        out.push(...suggestionLines);
        out.push("");
    }
    const serialized = out.join("\n");
    return serialized;
}

export function cellOfKind(kind: string): Cell {
    const uniqueId = crypto.randomUUID();
    return cellFromMarker(kind, {}, "", false, null, uniqueId);
}

function salientConceptReferencesIn(
    written: string,
): SalientConceptReference[] {
    const references: SalientConceptReference[] = [];
    for (const writtenReference of written.split(",")) {
        const readReference = SALIENT_CONCEPT_REFERENCE.exec(writtenReference);
        if (readReference === null) {
            continue;
        }
        const referenceId = readReference[1] ?? crypto.randomUUID();
        const cellId = readReference[2];
        const start = Number(readReference[3]);
        const end = Number(readReference[4]);
        const storyWordRange = new StoryWordRange(cellId, start, end);
        const reference = new SalientConceptReference(
            referenceId,
            storyWordRange,
        );
        references.push(reference);
    }
    return references;
}

function plotNodesIn(written: string): PlotNode[] {
    const nodes: PlotNode[] = [];
    for (const writtenNode of written.split(",")) {
        const readNode = PLOT_NODE.exec(writtenNode);
        if (readNode === null) {
            continue;
        }
        const cellId = readNode[2];
        const start = Number(readNode[3]);
        const end = Number(readNode[4]);
        const storyWordRange = new StoryWordRange(cellId, start, end);
        const node = new PlotNode(readNode[1], storyWordRange);
        nodes.push(node);
    }
    return nodes;
}

function plotEdgesIn(written: string): PlotEdge[] {
    const edges: PlotEdge[] = [];
    for (const writtenEdge of written.split(",")) {
        const readEdge = PLOT_EDGE.exec(writtenEdge);
        if (readEdge === null) {
            continue;
        }
        const edge = new PlotEdge(readEdge[1], readEdge[2], readEdge[3]);
        edges.push(edge);
    }
    return edges;
}

function cellIdsIn(written: string): string[] {
    const parts = written
        .split(",")
        .map((writtenConcept) => writtenConcept.trim());
    const concepts = parts.filter((conceptId) => conceptId !== "");
    return concepts;
}

export function cellFromMarker(
    kind: string,
    attrs: Record<string, string>,
    source: string,
    folded: boolean,
    at: readonly [number, number] | null,
    uniqueId: string,
): Cell {
    switch (kind) {
        case MARKDOWN:
            return new MarkdownCell(source, folded, at, uniqueId);
        case CHAPTER:
            return new ChapterCell(
                attrs[TITLE] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case PART:
            return new PartCell(
                attrs[TITLE] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case DIVIDER:
            return new DividerCell(source, folded, at, uniqueId);
        case TITLE_PAGE:
            return new TitlePageCell(
                attrs[TITLE] ?? "",
                attrs[SUBTITLE] ?? "",
                attrs[AUTHOR] ?? "",
                attrs[PUBLISHER] ?? "",
                attrs[DATE] ?? "",
                attrs[VERSION] ?? "",
                attrs[ISBN] ?? "",
                attrs[COVER_DESIGNER] ?? "",
                attrs[LANGUAGE] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case IMAGE:
            return new ImageCell(
                attrs[SRC] ?? "",
                attrs[FULL_PAGE] !== NO,
                source,
                folded,
                at,
                uniqueId,
            );
        case TABLE_OF_CONTENTS:
            return new TableOfContentsCell(source, folded, at, uniqueId);
        case DISCLAIMER:
            return new DisclaimerCell(
                attrs[TITLE] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case ABOUT:
            return new AboutCell(
                attrs[KDP] ?? "",
                attrs[WEBSITE] ?? "",
                attrs[SUBSTACK] ?? "",
                attrs[PORTRAIT] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case BLURB:
            return new BlurbCell(source, folded, at, uniqueId);
        case NOTE:
            return new NoteCell(source, folded, at, uniqueId);
        case RECAP:
            return new RecapCell(
                attrs[DOCUMENTS] ?? "",
                source,
                folded,
                at,
                uniqueId,
            );
        case SALIENT_CONCEPT: {
            const references = salientConceptReferencesIn(
                attrs[SALIENT_CONCEPT_REFERENCES] ?? "",
            );
            return new SalientConceptCell(
                attrs[TITLE] ?? "",
                references,
                source,
                folded,
                at,
                uniqueId,
            );
        }
        case PLOT: {
            const edges = plotEdgesIn(attrs[PLOT_EDGES] ?? "");
            const concepts = cellIdsIn(attrs[PLOT_CONCEPTS] ?? "");
            const characters = cellIdsIn(attrs[PLOT_CHARACTERS] ?? "");
            // A plot written before plots had events keeps its nodes in its
            // marker and its overview in its body; it is written back with events.
            if (attrs[PLOT_NODES] !== undefined) {
                const nodes = plotNodesIn(attrs[PLOT_NODES]);
                return new PlotCell(
                    attrs[TITLE] ?? "",
                    nodes,
                    edges,
                    source,
                    folded,
                    at,
                    uniqueId,
                    concepts,
                    characters,
                );
            }
            return PlotCell.fromBody(
                attrs[TITLE] ?? "",
                edges,
                source,
                folded,
                at,
                uniqueId,
                concepts,
                characters,
            );
        }
        case CHARACTER: {
            const concepts = cellIdsIn(attrs[CHARACTER_CONCEPTS] ?? "");
            return new CharacterCell(
                attrs[TITLE] ?? "",
                source,
                folded,
                at,
                uniqueId,
                concepts,
            );
        }
        case PLACE:
            return new PlaceCell(
                attrs[TITLE] ?? "",
                source,
                folded,
                at,
                uniqueId,
                attrs[PLACE_PARENT] ?? "",
            );
        default:
            return new UnknownCell(kind, attrs, source, folded, at, uniqueId);
    }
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

export function markerAttributesFor(cell: Cell): Record<string, string> {
    let attributes: Record<string, string> = {};
    if (
        cell instanceof ChapterCell ||
        cell instanceof PartCell ||
        cell instanceof DisclaimerCell
    ) {
        attributes = { [TITLE]: cell.title };
    }
    if (cell instanceof TitlePageCell) {
        attributes = {
            [TITLE]: cell.title,
            [SUBTITLE]: cell.subtitle,
            [AUTHOR]: cell.author,
            [PUBLISHER]: cell.publisher,
            [DATE]: cell.date,
            [VERSION]: cell.version,
            [ISBN]: cell.isbn,
            [COVER_DESIGNER]: cell.coverDesigner,
            [LANGUAGE]: cell.language,
        };
    }
    if (cell instanceof ImageCell) {
        const fullPage = cell.fullPage ? "" : NO;
        attributes = { [SRC]: cell.src, [FULL_PAGE]: fullPage };
    }
    if (cell instanceof AboutCell) {
        attributes = {
            [KDP]: cell.kdp,
            [WEBSITE]: cell.website,
            [SUBSTACK]: cell.substack,
            [PORTRAIT]: cell.portrait,
        };
    }
    if (cell instanceof RecapCell) {
        attributes = { [DOCUMENTS]: cell.documents };
    }
    if (cell instanceof SalientConceptCell) {
        const serializedReferences = cell.references.map(
            (reference) =>
                `${reference.referenceId}:${reference.storyWordRange.cellId}:${reference.storyWordRange.start}-${reference.storyWordRange.end}`,
        );
        const references = serializedReferences.join(", ");
        attributes = {
            [TITLE]: cell.title,
            [SALIENT_CONCEPT_REFERENCES]: references,
        };
    }
    if (cell instanceof PlotCell) {
        const serializedEdges = cell.edges.map(
            (edge) => `${edge.edgeId}:${edge.fromNodeId}>${edge.toNodeId}`,
        );
        const edges = serializedEdges.join(", ");
        const concepts = cell.conceptIds.join(", ");
        const characters = cell.characterIds.join(", ");
        attributes = {
            [TITLE]: cell.title,
            [PLOT_EDGES]: edges,
            [PLOT_CONCEPTS]: concepts,
            [PLOT_CHARACTERS]: characters,
        };
    }
    if (cell instanceof CharacterCell) {
        const concepts = cell.conceptIds.join(", ");
        attributes = { [TITLE]: cell.title, [CHARACTER_CONCEPTS]: concepts };
    }
    if (cell instanceof PlaceCell) {
        attributes = { [TITLE]: cell.title, [PLACE_PARENT]: cell.parentId };
    }
    if (cell instanceof UnknownCell) {
        const unknownAttributes = { ...cell.attrs };
        return unknownAttributes;
    }
    const entriesWithValues = Object.entries(attributes).filter(
        ([, value]) => value !== "",
    );
    const attributesWithValues = Object.fromEntries(entriesWithValues);
    return attributesWithValues;
}

export function markerFor(cell: Cell): string {
    const attributesOfTheKind = markerAttributesFor(cell);
    const writtenAttrs = {
        [UNIQUE_ID]: cell.uniqueId,
        ...attributesOfTheKind,
        ...(cell.folded ? { [FOLDED]: TRUE } : {}),
    };
    const said = Object.entries(writtenAttrs)
        .map(([name, value]) => ` ${name}="${writtenAttributeValue(value)}"`)
        .join("");
    return `<!-- cell: ${cell.kind}${said} -->`;
}
