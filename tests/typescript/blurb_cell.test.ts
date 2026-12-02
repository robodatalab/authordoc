import { describe, expect, it } from "vitest";

import { BlurbCell } from "../../typescript/storydoc/cells/blurb_cell";

describe("the blurb text of a blurb cell", () => {
    it("is the text under the marker", () => {
        const blurb = BlurbCell.deserialize('<!-- cell: blurb id="b1" -->\n\nA woman loses her name.');

        expect(blurb.blurbText).toBe("A woman loses her name.");
    });

    it("is written under the marker once set", () => {
        const blurb = new BlurbCell("A woman loses her name.", false, "b1");

        blurb.setBlurbText("A woman finds her name.");

        expect([blurb.blurbText, blurb.serialize()]).toEqual([
            "A woman finds her name.",
            '<!-- cell: blurb id="b1" -->\n\nA woman finds her name.',
        ]);
    });
});
