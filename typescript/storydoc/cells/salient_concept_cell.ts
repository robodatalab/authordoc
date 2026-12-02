import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";
import { StoryWordRange } from "./story_word_range";

export const SALIENT_CONCEPT = "salient-concept";

const TITLE = "title";
const REFERENCES = "words";

const REFERENCE = /^\s*(?:([^:\s]+):)?([^:\s]+):(\d+)-(\d+)\s*$/;

export class SalientConceptReference {
    constructor(
        readonly referenceId: string,
        readonly storyWordRange: StoryWordRange,
    ) {}
}

export class SalientConceptCell extends Cell {
    readonly references: readonly SalientConceptReference[];

    constructor(
        readonly title: string = "",
        references: readonly SalientConceptReference[] = [],
        readonly source: string = "",
        readonly folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
        // Kept as a frozen copy, whatever array they come as, so that no one
        // changes them in place.
        this.references = Object.freeze([...references]);
    }

    setSource(source: string): SalientConceptCell {
        return new SalientConceptCell(
            this.title,
            this.references,
            source,
            this.folded,
            this.uniqueId,
        );
    }

    setFolded(folded: boolean): SalientConceptCell {
        return new SalientConceptCell(
            this.title,
            this.references,
            this.source,
            folded,
            this.uniqueId,
        );
    }

    serialize(): string {
        const serializedReferences = this.references.map(
            (reference) =>
                `${reference.referenceId}:${reference.storyWordRange.cellId}:${reference.storyWordRange.start}-${reference.storyWordRange.end}`,
        );
        const references = serializedReferences.join(", ");
        const allAttributes = {
            [TITLE]: this.title,
            [REFERENCES]: references,
        };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            SALIENT_CONCEPT,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): SalientConceptCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const serializedReferences = attributes[REFERENCES] ?? "";
        const references: SalientConceptReference[] = [];
        for (const serializedReference of serializedReferences.split(",")) {
            const referenceMatch = REFERENCE.exec(serializedReference);
            if (referenceMatch === null) {
                continue;
            }
            const referenceId = referenceMatch[1] ?? crypto.randomUUID();
            const cellId = referenceMatch[2];
            const start = Number(referenceMatch[3]);
            const end = Number(referenceMatch[4]);
            const storyWordRange = new StoryWordRange(cellId, start, end);
            const reference = new SalientConceptReference(
                referenceId,
                storyWordRange,
            );
            references.push(reference);
        }
        const salientConcept = new SalientConceptCell(
            title,
            references,
            source,
            folded,
            uniqueId,
        );
        return salientConcept;
    }
}
