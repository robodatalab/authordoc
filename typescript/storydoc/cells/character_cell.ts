import type { Document } from "../storydoc";
import { Cell } from "../cell";
import {
    deserializeAttributes,
    deserializeFolded,
    deserializeSource,
    deserializeUniqueId,
    serializeCell,
} from "../parser";
import { SalientConceptCell } from "./salient_concept_cell";

export const CHARACTER = "character";

const TITLE = "title";
const CONCEPTS = "concepts";

export class CharacterCell extends Cell {
    readonly conceptIds: readonly string[];

    constructor(
        readonly title: string = "",
        source: string = "",
        folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
        concepts: readonly string[] = [],
    ) {
        super(source, folded, uniqueId);
        this.conceptIds = Object.freeze([...concepts]);
    }

    concepts(document: Document): SalientConceptCell[] {
        const referencedCells = this.conceptIds.map((conceptId) =>
            document.cellWithId(conceptId),
        );
        const concepts = referencedCells.filter(
            (cell) => cell instanceof SalientConceptCell,
        );
        return concepts;
    }

    withConcepts(concepts: readonly SalientConceptCell[]): CharacterCell {
        const conceptIds = concepts.map((concept) => concept.uniqueId);
        const updatedCell = new CharacterCell(
            this.title,
            this.source,
            this.folded,
            this.uniqueId,
            conceptIds,
        );
        return updatedCell;
    }

    withSource(source: string): CharacterCell {
        return new CharacterCell(
            this.title,
            source,
            this.folded,
            this.uniqueId,
            this.conceptIds,
        );
    }

    withFolded(folded: boolean): CharacterCell {
        return new CharacterCell(
            this.title,
            this.source,
            folded,
            this.uniqueId,
            this.conceptIds,
        );
    }

    serialize(): string {
        const concepts = this.conceptIds.join(", ");
        const allAttributes = { [TITLE]: this.title, [CONCEPTS]: concepts };
        const entriesWithValues = Object.entries(allAttributes).filter(
            ([, value]) => value !== "",
        );
        const attributes = Object.fromEntries(entriesWithValues);
        const text = serializeCell(
            CHARACTER,
            this.uniqueId,
            attributes,
            this.folded,
            this.source,
        );
        return text;
    }

    static deserialize(text: string): CharacterCell {
        const attributes = deserializeAttributes(text);
        const source = deserializeSource(text);
        const folded = deserializeFolded(text);
        const uniqueId = deserializeUniqueId(text);
        const title = attributes[TITLE] ?? "";
        const serializedConceptIds = attributes[CONCEPTS] ?? "";
        const trimmedConceptIds = serializedConceptIds
            .split(",")
            .map((conceptId) => conceptId.trim());
        const conceptIds = trimmedConceptIds.filter(
            (conceptId) => conceptId !== "",
        );
        const character = new CharacterCell(
            title,
            source,
            folded,
            uniqueId,
            conceptIds,
        );
        return character;
    }
}
