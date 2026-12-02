import type { Document } from "../storydoc";
import { Cell } from "../cell";
import {
    attributesIn,
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
    writtenAttributeValue,
} from "../parser";
import { CharacterCell } from "./character_cell";
import { PlaceCell } from "./place_cell";
import { SalientConceptCell } from "./salient_concept_cell";
import { StoryWordRange } from "./story_word_range";

export const PLOT = "plot";

// A plot's body is its overview and its events, written to a rigid schema, one
// element to a line:
//
//     <ol title="How Captain Varn gave her life to buy her daughter time.">
//     <li id="e1" timestamp="1.1" place="h1" characters="v1, d1" words="m1:412-468">Captain Varn watches the news with her daughter.</li>
//     <li id="e2" timestamp="1.2" place="c1" characters="v1">Varn is given command of the corvette.</li>
//     </ol>
//
// The attributes are written as a cell marker's are, and an event's summary is
// the rest of its line, up to the closing tag. The timestamps are a clock the
// whole manuscript shares, so a plot skips the moments nothing happens in it;
// `place` and `characters` are the ids of the place the event happens in and of
// the characters in it; and `words`
// are the id of the cell and the characters of its text that tell the event,
// once there are any.
const ATTRIBUTES = String.raw`((?:\s+[A-Za-z0-9][A-Za-z0-9_-]*\s*=\s*"(?:[^"\\]|\\.)*")*)\s*`;
const EVENTS_OPENED = new RegExp(String.raw`^<ol${ATTRIBUTES}>$`);
const EVENT = new RegExp(String.raw`^<li${ATTRIBUTES}>(.*)</li>$`);
const EVENTS_CLOSED = "</ol>";
const EVENT_WORDS = /^([^:\s]+):(\d+)-(\d+)$/;

const OVERVIEW = "title";
const EVENT_ID = "id";
const TIMESTAMP = "timestamp";
const PLACE = "place";
const CHARACTERS = "characters";
const WORDS = "words";

const PLOT_TITLE = "title";
const PLOT_EDGES = "edges";
const PLOT_CONCEPTS = "concepts";
const PLOT_CHARACTERS = "characters";
const PLOT_LEGACY_NODES = "nodes";

const PLOT_EDGE = /^\s*([^:\s]+):([^>\s]+)>(\S+)\s*$/;
const PLOT_LEGACY_NODE = /^\s*([^:\s]+):([^:\s]+):(\d+)-(\d+)\s*$/;

export class PlotNode {
    readonly characterIds: readonly string[];

    constructor(
        readonly nodeId: string,
        readonly storyWordRange: StoryWordRange | null,
        readonly timestamp: string = "",
        readonly placeId: string = "",
        characterIds: readonly string[] = [],
        readonly summary: string = "",
    ) {
        this.characterIds = Object.freeze([...characterIds]);
    }

    place(document: Document): PlaceCell | undefined {
        const referenced = document.cellWithId(this.placeId);
        const place = referenced instanceof PlaceCell ? referenced : undefined;
        return place;
    }

    characters(document: Document): CharacterCell[] {
        const referenced = this.characterIds.map((characterId) =>
            document.cellWithId(characterId),
        );
        const characters = referenced.filter(
            (cell) => cell instanceof CharacterCell,
        );
        return characters;
    }

    withStoryWordRange(storyWordRange: StoryWordRange | null): PlotNode {
        return new PlotNode(
            this.nodeId,
            storyWordRange,
            this.timestamp,
            this.placeId,
            this.characterIds,
            this.summary,
        );
    }

    withTimestamp(timestamp: string): PlotNode {
        return new PlotNode(
            this.nodeId,
            this.storyWordRange,
            timestamp,
            this.placeId,
            this.characterIds,
            this.summary,
        );
    }

    withPlace(place: PlaceCell | null): PlotNode {
        const placeId = place?.uniqueId ?? "";
        return new PlotNode(
            this.nodeId,
            this.storyWordRange,
            this.timestamp,
            placeId,
            this.characterIds,
            this.summary,
        );
    }

    withCharacters(characters: readonly CharacterCell[]): PlotNode {
        const characterIds = characters.map((character) => character.uniqueId);
        return new PlotNode(
            this.nodeId,
            this.storyWordRange,
            this.timestamp,
            this.placeId,
            characterIds,
            this.summary,
        );
    }

    withSummary(summary: string): PlotNode {
        return new PlotNode(
            this.nodeId,
            this.storyWordRange,
            this.timestamp,
            this.placeId,
            this.characterIds,
            summary,
        );
    }
}

export class PlotEdge {
    constructor(
        readonly edgeId: string,
        readonly fromNodeId: string,
        readonly toNodeId: string,
    ) {}
}

export class PlotCell extends Cell {
    readonly nodes: readonly PlotNode[];
    readonly edges: readonly PlotEdge[];
    // The ids of the salient concepts the plot references.
    readonly conceptIds: readonly string[];
    readonly characterIds: readonly string[];

    constructor(
        readonly title: string = "",
        nodes: readonly PlotNode[] = [],
        edges: readonly PlotEdge[] = [],
        readonly overview: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
        concepts: readonly string[] = [],
        characters: readonly string[] = [],
    ) {
        super(writtenPlotBody(overview, nodes), folded, uniqueId);
        // Kept as frozen copies, whatever arrays they come as, so that no one
        // changes them in place.
        this.nodes = Object.freeze([...nodes]);
        this.edges = Object.freeze([...edges]);
        this.conceptIds = Object.freeze([...concepts]);
        this.characterIds = Object.freeze([...characters]);
    }

    /** The plot whose body is `body`: its overview and events read from it. */
    static fromBody(
        title: string,
        edges: readonly PlotEdge[],
        body: string,
        folded: boolean,
        uniqueId: string,
        concepts: readonly string[],
        characters: readonly string[],
    ): PlotCell {
        const [overview, nodes] = plotBodyRead(body);
        return new PlotCell(
            title,
            nodes,
            edges,
            overview,
            folded,
            uniqueId,
            concepts,
            characters,
        );
    }

    getNodeById(nodeId: string): PlotNode {
        const node = this.nodes.find((node) => node.nodeId === nodeId);
        if (node === undefined) {
            throw new Error(nodeId);
        }
        return node;
    }

    /** The plot's edges that lead to `node`, in the plot's order. */
    inboundEdges(node: PlotNode): PlotEdge[] {
        const inbound = this.edges.filter((edge) => edge.toNodeId === node.nodeId);
        return inbound;
    }

    /** The plot's edges that leave `node`, in the plot's order. */
    outboundEdges(node: PlotNode): PlotEdge[] {
        const outbound = this.edges.filter((edge) => edge.fromNodeId === node.nodeId);
        return outbound;
    }

    /**
     * The salient concepts of `document` the plot references, in the order it
     * references them; a concept the document no longer has is left out.
     */
    concepts(document: Document): SalientConceptCell[] {
        const referenced = this.conceptIds.map((conceptId) =>
            document.cellWithId(conceptId),
        );
        const concepts = referenced.filter(
            (cell) => cell instanceof SalientConceptCell,
        );
        return concepts;
    }

    withSource(source: string): PlotCell {
        return PlotCell.fromBody(
            this.title,
            this.edges,
            source,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
    }

    withFolded(folded: boolean): PlotCell {
        return new PlotCell(
            this.title,
            this.nodes,
            this.edges,
            this.overview,
            folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
    }

    withOverview(overview: string): PlotCell {
        return new PlotCell(
            this.title,
            this.nodes,
            this.edges,
            overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
    }

    withTitle(title: string): PlotCell {
        const retitled = new PlotCell(
            title,
            this.nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
        return retitled;
    }

    withNodes(nodes: readonly PlotNode[]): PlotCell {
        const withTheNodes = new PlotCell(
            this.title,
            nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
        return withTheNodes;
    }

    withEdges(edges: readonly PlotEdge[]): PlotCell {
        const withTheEdges = new PlotCell(
            this.title,
            this.nodes,
            edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
        return withTheEdges;
    }

    /** The plot referencing `concepts`, in their order. */
    withConcepts(concepts: readonly SalientConceptCell[]): PlotCell {
        const conceptIds = concepts.map((concept) => concept.uniqueId);
        const referencing = new PlotCell(
            this.title,
            this.nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            conceptIds,
            this.characterIds,
        );
        return referencing;
    }

    characters(document: Document): CharacterCell[] {
        const referenced = this.characterIds.map((characterId) =>
            document.cellWithId(characterId),
        );
        const characters = referenced.filter(
            (cell) => cell instanceof CharacterCell,
        );
        return characters;
    }

    withCharacters(characters: readonly CharacterCell[]): PlotCell {
        const characterIds = characters.map((character) => character.uniqueId);
        const referencing = new PlotCell(
            this.title,
            this.nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            characterIds,
        );
        return referencing;
    }

    /** The plot with `node` in place of its event of the same id. */
    withNode(node: PlotNode): PlotCell {
        const nodes = this.nodes.map((nodeInThePlot) =>
            nodeInThePlot.nodeId === node.nodeId ? node : nodeInThePlot,
        );
        return new PlotCell(
            this.title,
            nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
    }

    withNodeMovedInPlaceOf(nodeId: string, inPlaceOfNodeId: string): PlotCell {
        const nodeMoved = this.nodes.find((node) => node.nodeId === nodeId);
        const placeTaken = this.nodes.findIndex(
            (node) => node.nodeId === inPlaceOfNodeId,
        );
        if (nodeMoved === undefined || placeTaken < 0) {
            return this;
        }
        const nodesLeft = this.nodes.filter((node) => node.nodeId !== nodeId);
        const nodes = [
            ...nodesLeft.slice(0, placeTaken),
            nodeMoved,
            ...nodesLeft.slice(placeTaken),
        ];
        return new PlotCell(
            this.title,
            nodes,
            this.edges,
            this.overview,
            this.folded,
            this.uniqueId,
            this.conceptIds,
            this.characterIds,
        );
    }

    serialize(): string {
        const serializedEdges = this.edges.map(
            (edge) => `${edge.edgeId}:${edge.fromNodeId}>${edge.toNodeId}`,
        );
        const edges = serializedEdges.join(", ");
        const concepts = this.conceptIds.join(", ");
        const characters = this.characterIds.join(", ");
        const allAttributes = {
            [PLOT_TITLE]: this.title,
            [PLOT_EDGES]: edges,
            [PLOT_CONCEPTS]: concepts,
            [PLOT_CHARACTERS]: characters,
        };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            PLOT,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): PlotCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[PLOT_TITLE] ?? "";
        const serializedEdges = attributes[PLOT_EDGES] ?? "";
        const edges = deserializeEdges(serializedEdges);
        const serializedConceptIds = attributes[PLOT_CONCEPTS] ?? "";
        const conceptIds = deserializeCellIds(serializedConceptIds);
        const serializedCharacterIds = attributes[PLOT_CHARACTERS] ?? "";
        const characterIds = deserializeCellIds(serializedCharacterIds);
        const serializedLegacyNodes = attributes[PLOT_LEGACY_NODES];
        if (serializedLegacyNodes !== undefined) {
            const legacyNodes = deserializeLegacyNodes(serializedLegacyNodes);
            const legacyPlot = new PlotCell(
                title,
                legacyNodes,
                edges,
                source,
                folded,
                uniqueId,
                conceptIds,
                characterIds,
            );
            return legacyPlot;
        }
        const plot = PlotCell.fromBody(
            title,
            edges,
            source,
            folded,
            uniqueId,
            conceptIds,
            characterIds,
        );
        return plot;
    }
}

/**
 * A plot's body as the schema writes it; nothing at all for a plot with neither
 * an overview nor events.
 */
export function writtenPlotBody(
    overview: string,
    nodes: readonly PlotNode[],
): string {
    if (overview === "" && nodes.length === 0) {
        return "";
    }
    const opened = `<ol${writtenAttributes([[OVERVIEW, overview]])}>`;
    const events = nodes.map(writtenPlotEvent);
    return [opened, ...events, EVENTS_CLOSED].join("\n");
}

/**
 * The overview and the events a plot's body holds. A body that is not a list of
 * events — one written before plots had events, or one never given any — is
 * all overview.
 */
export function plotBodyRead(body: string): [string, PlotNode[]] {
    const lines = body
        .split("\n")
        .map((line) => line.trim())
        .filter((line) => line !== "");
    const opened = lines.length > 0 ? EVENTS_OPENED.exec(lines[0]) : null;
    if (opened === null) {
        return [body, []];
    }
    const overview = attributesIn(opened[1])[OVERVIEW] ?? "";
    const nodes: PlotNode[] = [];
    for (const line of lines.slice(1)) {
        if (line === EVENTS_CLOSED) {
            break;
        }
        const event = EVENT.exec(line);
        if (event === null) {
            continue;
        }
        const node = plotEventRead(event[1], event[2]);
        nodes.push(node);
    }
    return [overview, nodes];
}

function plotEventRead(writtenAttributes: string, summary: string): PlotNode {
    const attributes = attributesIn(writtenAttributes);
    const nodeId = attributes[EVENT_ID] || crypto.randomUUID();
    const words = EVENT_WORDS.exec(attributes[WORDS] ?? "");
    const storyWordRange =
        words === null
            ? null
            : new StoryWordRange(words[1], Number(words[2]), Number(words[3]));
    const writtenCharacterIds = (attributes[CHARACTERS] ?? "")
        .split(",")
        .map((characterId) => characterId.trim());
    const characterIds = writtenCharacterIds.filter(
        (characterId) => characterId !== "",
    );
    return new PlotNode(
        nodeId,
        storyWordRange,
        attributes[TIMESTAMP] ?? "",
        attributes[PLACE] ?? "",
        characterIds,
        summary.trim(),
    );
}

function writtenPlotEvent(node: PlotNode): string {
    const words =
        node.storyWordRange === null
            ? ""
            : `${node.storyWordRange.cellId}:${node.storyWordRange.start}-${node.storyWordRange.end}`;
    const characterIds = node.characterIds.join(", ");
    const attributes = writtenAttributes([
        [EVENT_ID, node.nodeId],
        [TIMESTAMP, node.timestamp],
        [PLACE, node.placeId],
        [CHARACTERS, characterIds],
        [WORDS, words],
    ]);
    // An event is one line, so a summary is too.
    const summary = node.summary.replace(/\s*\n\s*/g, " ");
    return `<li${attributes}>${summary}</li>`;
}

function writtenAttributes(attributes: readonly [string, string][]): string {
    return attributes
        .filter(([, value]) => value !== "")
        .map(([name, value]) => ` ${name}="${writtenAttributeValue(value)}"`)
        .join("");
}

function deserializeEdges(serializedEdges: string): PlotEdge[] {
    const edges: PlotEdge[] = [];
    for (const serializedEdge of serializedEdges.split(",")) {
        const edgeMatch = PLOT_EDGE.exec(serializedEdge);
        if (edgeMatch === null) {
            continue;
        }
        const edgeId = edgeMatch[1];
        const fromNodeId = edgeMatch[2];
        const toNodeId = edgeMatch[3];
        const edge = new PlotEdge(edgeId, fromNodeId, toNodeId);
        edges.push(edge);
    }
    return edges;
}

function deserializeLegacyNodes(serializedNodes: string): PlotNode[] {
    const nodes: PlotNode[] = [];
    for (const serializedNode of serializedNodes.split(",")) {
        const nodeMatch = PLOT_LEGACY_NODE.exec(serializedNode);
        if (nodeMatch === null) {
            continue;
        }
        const nodeId = nodeMatch[1];
        const cellId = nodeMatch[2];
        const start = Number(nodeMatch[3]);
        const end = Number(nodeMatch[4]);
        const storyWordRange = new StoryWordRange(cellId, start, end);
        const node = new PlotNode(nodeId, storyWordRange);
        nodes.push(node);
    }
    return nodes;
}

function deserializeCellIds(serializedCellIds: string): string[] {
    const trimmedCellIds = serializedCellIds
        .split(",")
        .map((cellId) => cellId.trim());
    const cellIds = trimmedCellIds.filter((cellId) => cellId !== "");
    return cellIds;
}
