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
    private _conceptIds: readonly string[];

    constructor(
        readonly title: string = "",
        private _backstory: string = "",
        private _folded: boolean = false,
        uniqueId: string = crypto.randomUUID(),
        concepts: readonly string[] = [],
    ) {
        super(uniqueId);
        this._conceptIds = Object.freeze([...concepts]);
    }

    get conceptIds(): readonly string[] {
        return this._conceptIds;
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

    setConcepts(concepts: readonly SalientConceptCell[]): void {
        const conceptIds = concepts.map((concept) => concept.uniqueId);
        this._conceptIds = Object.freeze(conceptIds);
    }

    get backstory(): string {
        return this._backstory;
    }

    setBackstory(backstory: string): void {
        this._backstory = backstory;
    }

    getFolded(): boolean {
        return this._folded;
    }

    setFolded(folded: boolean): void {
        this._folded = folded;
    }

    clone(): CharacterCell {
        const clonedCell = new CharacterCell(
            this.title,
            this._backstory,
            this._folded,
            this.uniqueId,
            this.conceptIds,
        );
        return clonedCell;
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
            this._folded,
            this.backstory,
        );
        return text;
    }

    static deserialize(text: string): CharacterCell {
        const attributes = deserializeAttributes(text);
        const backstory = deserializeSource(text);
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
            backstory,
            folded,
            uniqueId,
            conceptIds,
        );
        return character;
    }
}
