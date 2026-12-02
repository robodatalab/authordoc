import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { PlaceCell } from "../../typescript/storydoc/cells/place_cell";

describe("a place's parent", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: character id="v1" title="Varn" -->',
        "",
    ].join("\n");

    it.each([
        ["the place of its id", "en", "en"],
        ["none when no cell has its id", "x9", undefined],
        ["none when the cell of its id is not a place", "v1", undefined],
        ["none when it names none", "", undefined],
    ])("is %s", (_, parentId, expected) => {
        const document = Document.deserialize(THE_STORY);
        const place = new PlaceCell("The lane", "", false, "l1", parentId);

        const parent = place.parent(document);

        expect(parent?.uniqueId).toBe(expected);
    });

    it.each([
        ["the place given", new PlaceCell("England", "", false, "en"), "en"],
        ["none, given none", null, ""],
    ])("is %s when replaced", (_, parent, expected) => {
        const place = new PlaceCell("Hollowmere village", "", false, "hv", "x9");

        const placed = place.withParent(parent);

        expect(placed.parentId).toBe(expected);
    });

    it.each([
        ["its description is rewritten", (place: PlaceCell) => place.withSource("A village of weavers.")],
        ["it is folded", (place: PlaceCell) => place.withFolded(true)],
    ])("is kept when %s", (_, change) => {
        const place = new PlaceCell("Hollowmere village", "", false, "hv", "en");

        const changed = change(place);

        expect(changed.parentId).toBe("en");
    });

    it("is written into the place's marker", () => {
        const england = new PlaceCell("England", "", false, "en");
        const village = new PlaceCell("Hollowmere village", "A village of weavers.", false, "hv");

        const placed = village.withParent(england);

        const written = Document.fromCells([placed]).text;
        expect(written).toBe(
            [
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
                "",
                "A village of weavers.",
                "",
            ].join("\n"),
        );
    });
});

describe("a place's ancestors", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["every place up to the outermost, the nearest first", "hv", ["hv", "en"]],
        ["none for the outermost", "", []],
        ["none when its parent is gone", "x9", []],
        ["none when the places it lies within lie within one another in a circle", "a", []],
    ])("are %s", (_, parentId, expected) => {
        const document = Document.deserialize(THE_STORY);
        const place = new PlaceCell("The lane", "", false, "ln", parentId);

        const ancestors = place.ancestors(document);

        expect(ancestors.map((ancestor) => ancestor.uniqueId)).toEqual(expected);
    });
});

describe("a place's children", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->',
        "",
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["the places whose parent it is, in the order of the story", "en", ["hv", "hg"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = Document.deserialize(THE_STORY);
        const place = new PlaceCell("", "", false, placeId);

        const children = place.children(document);

        expect(children.map((child) => child.uniqueId)).toEqual(expected);
    });
});
