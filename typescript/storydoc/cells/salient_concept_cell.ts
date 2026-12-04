import { Cell } from "../cell";
import { register } from "../cell_registry";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeKind,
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

@register(SALIENT_CONCEPT)
export class SalientConceptCell extends Cell {
    private _references: readonly SalientConceptReference[];

    constructor(
        readonly title: string = "",
        references: readonly SalientConceptReference[] = [],
        private _description: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
    ) {
        super(uniqueId);
        // Kept as a frozen copy, whatever array they come as, so that no one
        // changes them in place.
        this._references = Object.freeze([...references]);
    }

    get references(): readonly SalientConceptReference[] {
        return this._references;
    }

    setReferences(references: readonly SalientConceptReference[]): void {
        this._references = Object.freeze([...references]);
    }

    get description(): string {
        return this._description;
    }

    setDescription(description: string): void {
        this._description = description;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    protected serializeImpl(): string {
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
            this._folded,
            this.description,
        );
        return text;
    }

    protected static deserializeImpl(text: string): SalientConceptCell {
        const kind = deserializeKind(text);
        if (kind !== SALIENT_CONCEPT) {
            throw new Error(`No "${SALIENT_CONCEPT}" cell is written as "${kind}"`);
        }
        const attributes = deserializeAttributes(text);
        const description = deserializeSource(text);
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
            description,
            folded,
            uniqueId,
        );
        return salientConcept;
    }
}
