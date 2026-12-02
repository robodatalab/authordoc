import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { Document } from "../../typescript/storydoc/storydoc";
import { PlaceCell } from "../../typescript/storydoc/cells/place_cell";
import { BreadthFirstPlacesIterator } from "../../typescript/iterators/breadth_first_places_iterator";
import { DepthFirstPlacesIterator } from "../../typescript/iterators/depth_first_places_iterator";
import { TopLevelPlacesIterator } from "../../typescript/iterators/top_level_places_iterator";

describe("a document's places", () => {
    it.each([
        [
            "the places that lie within no other, in the order of the story",
            [
                '<!-- cell: place id="en" title="England" -->',
                '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
                '<!-- cell: place id="ws" title="Westmarch" -->',
            ],
            ["en", "ws"],
        ],
        [
            "the places whose parent is gone or that lie within one another in a circle",
            [
                '<!-- cell: place id="o" title="Orbit" parent="x9" -->',
                '<!-- cell: place id="a" title="A" parent="b" -->',
                '<!-- cell: place id="b" title="B" parent="a" -->',
            ],
            ["o", "a", "b"],
        ],
    ])("are %s", (_, written, expected) => {
        const document = Document.deserialize(written.join("\n\n"));

        const topLevelPlaces = new TopLevelPlacesIterator(document);
        const places = [...topLevelPlaces];

        expect(places.map((place) => place.uniqueId)).toEqual(expected);
    });
});

describe("the places within a place", () => {
    const THE_STORY = [
        '<!-- cell: place id="en" title="England" -->',
        "",
        '<!-- cell: place id="hv" title="Hollowmere village" parent="en" -->',
        "",
        '<!-- cell: place id="ln" title="The lane" parent="hv" -->',
        "",
        '<!-- cell: place id="hg" title="Harrowgate" parent="en" -->',
        "",
        '<!-- cell: place id="mk" title="The market" parent="hg" -->',
        "",
        '<!-- cell: place id="a" title="A" parent="b" -->',
        "",
        '<!-- cell: place id="b" title="B" parent="a" -->',
        "",
    ].join("\n");

    it.each([
        ["every one, breadth first", "en", ["hv", "hg", "ln", "mk"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = Document.deserialize(THE_STORY);
        const place = new PlaceCell("", "", false, placeId);

        const placesBreadthFirst = new BreadthFirstPlacesIterator(document, place);

        expect(Array.from(placesBreadthFirst, (nested) => nested.uniqueId)).toEqual(expected);
    });

    it.each([
        ["every one, depth first", "en", ["hv", "ln", "hg", "mk"]],
        ["none for a place with none within it", "ln", []],
        ["none for a place that lies within another in a circle", "a", []],
    ])("are %s", (_, placeId, expected) => {
        const document = Document.deserialize(THE_STORY);
        const place = new PlaceCell("", "", false, placeId);

        const placesDepthFirst = new DepthFirstPlacesIterator(document, place);

        expect(Array.from(placesDepthFirst, (nested) => nested.uniqueId)).toEqual(expected);
    });
});
