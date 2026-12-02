import { describe, expect, it } from "vitest";

import { AboutCell } from "../../typescript/storydoc/cells/about_cell";

describe("the author's bio of an about cell", () => {
    it("is the text under the marker", () => {
        const about = AboutCell.deserialize(
            '<!-- cell: about id="a1" website="writer.example" -->\n\nA. Writer writes about doors.',
        );

        expect(about.authorsBio).toBe("A. Writer writes about doors.");
    });

    it("is written under the marker once set", () => {
        const about = new AboutCell("", "writer.example", "", "", "A. Writer writes about doors.", false, "a1");

        about.setAuthorsBio("A. Writer writes about bells.");

        expect([about.authorsBio, about.serialize()]).toEqual([
            "A. Writer writes about bells.",
            '<!-- cell: about id="a1" website="writer.example" -->\n\nA. Writer writes about bells.',
        ]);
    });
});
