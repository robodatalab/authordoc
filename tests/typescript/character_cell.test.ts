import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { SalientConceptCell } from "../../typescript/storydoc/cells/salient_concept_cell";
import { CharacterCell } from "../../typescript/storydoc/cells/character_cell";
import { SalientConceptsIterator } from "../../typescript/iterators/salient_concepts_iterator";

describe("a character's concepts", () => {
    const THE_STORY = [
        '<!-- cell: salient-concept id="k1" title="Motherhood" -->',
        "",
        '<!-- cell: salient-concept id="k2" title="The promise" -->',
        "",
        '<!-- cell: character id="v1" title="Captain Varn" concepts="k2, v1, x9, k1" -->',
        "",
        "She left the fleet.",
        "",
    ].join("\n");

    it("are the salient concepts the character supports, in its order, leaving out what is no concept", () => {
        const document = Document.deserialize(THE_STORY);
        const varn = document.cellWithId("v1") as CharacterCell;

        const concepts = varn.concepts(document);

        const [motherhood, promise] = new SalientConceptsIterator(document);
        expect(concepts).toEqual([promise, motherhood]);
    });

    it.each([
        ["its backstory is rewritten", (character: CharacterCell) => character.withSource("She came back.")],
        ["it is folded", (character: CharacterCell) => character.withFolded(true)],
    ])("are kept when %s", (_, change) => {
        const character = new CharacterCell("Captain Varn", "", false, "v1", ["k1", "k2"]);

        const changed = change(character);

        expect(changed.conceptIds).toEqual(["k1", "k2"]);
    });

    it("are written into the character's marker", () => {
        const motherhood = new SalientConceptCell("Motherhood", [], "", false, "k1");
        const character = new CharacterCell("Captain Varn", "She left the fleet.", false, "v1");

        const supporting = character.withConcepts([motherhood]);

        const written = Document.fromCells([supporting]).text;
        expect(written).toBe(
            [
                '<!-- cell: character id="v1" title="Captain Varn" concepts="k1" -->',
                "",
                "She left the fleet.",
                "",
            ].join("\n"),
        );
    });
});
