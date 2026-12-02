import { describe, expect, it, vi } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import {
    SalientConceptCell,
    SalientConceptReference,
} from "../../typescript/storydoc/cells/salient_concept_cell";
import { StoryWordRange } from "../../typescript/storydoc/cells/story_word_range";

describe("a salient concept's references", () => {
    it("are read with their ids", () => {
        const document = Document.deserialize(
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
        );

        const [salientConcept] = document.cells;

        expect(salientConcept).toMatchObject({
            references: [
                new SalientConceptReference("r1", new StoryWordRange("m1", 8, 17)),
                new SalientConceptReference("r2", new StoryWordRange("m1", 0, 7)),
            ],
        });
    });

    it("are given an id when written without one", () => {
        vi.spyOn(crypto, "randomUUID").mockReturnValueOnce(
            "3f1c0e2a-0000-4000-8000-000000000001",
        );
        const document = Document.deserialize(
            '<!-- cell: salient-concept id="k1" title="Door" words="m1:8-17" -->\n',
        );

        const [salientConcept] = document.cells;

        expect(salientConcept).toMatchObject({
            references: [
                new SalientConceptReference(
                    "3f1c0e2a-0000-4000-8000-000000000001",
                    new StoryWordRange("m1", 8, 17),
                ),
            ],
        });
    });

    it("are written with their ids", () => {
        const salientConcept = new SalientConceptCell(
            "Door",
            [
                new SalientConceptReference("r1", new StoryWordRange("m1", 8, 17)),
                new SalientConceptReference("r2", new StoryWordRange("m1", 0, 7)),
            ],
            "",
            false,
            "k1",
        );

        const written = Document.fromCells([salientConcept]).text;

        expect(written).toBe(
            '<!-- cell: salient-concept id="k1" title="Door" words="r1:m1:8-17, r2:m1:0-7" -->\n',
        );
    });

    it("are replaced by new ones set in their place", () => {
        const oldRange = new StoryWordRange("m1", 8, 17);
        const oldReference = new SalientConceptReference("r1", oldRange);
        const newRange = new StoryWordRange("m1", 0, 7);
        const newReference = new SalientConceptReference("r2", newRange);
        const salientConcept = new SalientConceptCell("Door", [oldReference], "", false, "k1");

        salientConcept.setReferences([newReference]);

        expect(salientConcept.references).toEqual([newReference]);
    });
});
