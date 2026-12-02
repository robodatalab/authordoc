import type { Document } from "../storydoc";
import { Cell } from "../cell";
import { SalientConceptCell } from "./salient_concept_cell";

export const CHARACTER = "character";

export class CharacterCell extends Cell {
    readonly kind = CHARACTER;
    readonly conceptIds: readonly string[];

    constructor(
        readonly title: string = "",
        source: string = "",
        folded: boolean = false,
        at: readonly [number, number] | null = null,
        uniqueId: string = crypto.randomUUID(),
        concepts: readonly string[] = [],
    ) {
        super(source, folded, at, uniqueId);
        this.conceptIds = Object.freeze([...concepts]);
    }

    concepts(document: Document): SalientConceptCell[] {
        const referenced = this.conceptIds.map((conceptId) =>
            document.cellWithId(conceptId),
        );
        const concepts = referenced.filter(
            (cell) => cell instanceof SalientConceptCell,
        );
        return concepts;
    }

    withConcepts(concepts: readonly SalientConceptCell[]): CharacterCell {
        const conceptIds = concepts.map((concept) => concept.uniqueId);
        const supporting = new CharacterCell(
            this.title,
            this.source,
            this.folded,
            this.at,
            this.uniqueId,
            conceptIds,
        );
        return supporting;
    }

    withSource(source: string): CharacterCell {
        return new CharacterCell(
            this.title,
            source,
            this.folded,
            this.at,
            this.uniqueId,
            this.conceptIds,
        );
    }

    withFolded(folded: boolean): CharacterCell {
        return new CharacterCell(
            this.title,
            this.source,
            folded,
            this.at,
            this.uniqueId,
            this.conceptIds,
        );
    }
}
