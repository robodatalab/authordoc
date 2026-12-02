# Migrating to the canonical names

Many public names in `authordoc` were renamed to plain, conventional ones. Nothing about their behaviour changed: every rename below changes a name and nothing else, so updating a caller means replacing the old name with the new one.

One change in this release is not a rename: the general `Cell` type no longer has `source` or `folded`. It has its own section, [`Cell` no longer has `source` or `folded`](#cell-no-longer-has-source-or-folded).

Apart from that change, this document covers only the renames. It does not cover modules that moved or functions that were removed in the same release.

Each table lists the Python name and its TypeScript twin.

## Story sections

Module: `authordoc.story_sections` (Python), `authordoc/story_sections` (TypeScript).

| Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|
| `CellsInASection` | `Section` | `CellsInASection` | `Section` |
| `WhereACellStands` | `SectionLocation` | `WhereACellStands` | `SectionLocation` |
| `stands_outside_the_story` | `is_outside_story` | `standsOutsideTheStory` | `isOutsideStory` |
| `opens_a_section` | `is_section_start` | `opensASection` | `isSectionStart` |
| `a_section_of_kind_holds` | `section_can_contain` | `aSectionOfKindHolds` | `sectionCanContain` |
| `cells_within_a_section` | `section_cells` | `cellsWithinASection` | `sectionCells` |
| `where_a_cell_stands` | `find_section_location` | `whereACellStands` | `findSectionLocation` |
| `move_the_section_up` | `move_section_up` | `moveTheSectionUp` | `moveSectionUp` |
| `move_the_section_down` | `move_section_down` | `moveTheSectionDown` | `moveSectionDown` |
| `remove_the_section` | `remove_section` | `removeTheSection` | `removeSection` |
| (none) | (none) | `CellOfADocument` | `SectionCell` |

Fields of the two section types:

| Type | Old field | New field |
|---|---|---|
| `Section` | `within` | `subsections` |
| `SectionLocation` | `among` | `siblings` |
| `SectionLocation` | `under` | `ancestors` |

The third parameter of `find_section_location` was also renamed from `under` to `ancestors`. This matters only to Python callers that pass it by keyword.

## Diffs and changes

Module: `authordoc.diff` (Python), `authordoc/diff` (TypeScript).

| Type | Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|---|
| `AuthorDocDiff` | `apply_the_diff` | `apply` | `applyTheDiff` | `apply` |
| `AuthorDocDiff` | `followed_by` | `concat` | `followedBy` | `concat` |
| `AuthorDocDiff` | `empty` | `is_empty` | `empty` | `isEmpty` |
| `CellTextChanged` | `between` | `from_texts` | `between` | `fromTexts` |

`AuthorDocDiff.from_suggestion` takes its argument under the name `source_suggestion` (was `suggestion`). This matters only to Python callers that pass it by keyword.

## Story annotations

Module: `authordoc.iterators.story_annotations_iterator` (Python), `authordoc/iterators/story_annotations_iterator` (TypeScript).

| Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|
| `StoryWordRangeInTheStory` | `StoryPassage` | `StoryWordRangeInTheStory` | `StoryPassage` |
| `StoryAnnotationInTheStory` | `StoryAnnotation` | `StoryAnnotationInTheStory` | `StoryAnnotation` |
| `words_it_covers` (field) | `covered_text` | `wordsItCovers` (field) | `coveredText` |

## Plot cell

Module: `authordoc.storydoc.cells.plot_cell` (Python), `authordoc/storydoc/cells/plot_cell` (TypeScript).

| Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|
| `written_plot_body` | `serialize_plot_body` | `writtenPlotBody` | `serializePlotBody` |
| `plot_body_read` | `deserialize_plot_body` | `plotBodyRead` | `deserializePlotBody` |
| (none) | (none) | `PlotCell.withNodeMovedInPlaceOf` | `PlotCell.withNodeMovedTo` |

## Parser tools

Module: `authordoc.storydoc.parser` (Python), `authordoc/storydoc/parser` (TypeScript).

| Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|
| `attributes_in` | `parse_attributes` | `attributesIn` | `parseAttributes` |
| `written_attribute_value` | `escape_attribute_value` | `writtenAttributeValue` | `escapeAttributeValue` |
| `WRITTEN_ATTRIBUTE` | `ATTRIBUTE_PATTERN` | `WRITTEN_ATTRIBUTE` | `ATTRIBUTE_PATTERN` |

## Setters

Every method named `with_…` (Python) or `with…` (TypeScript) that returns a copy with one value replaced is now named `set_…` or `set…`. The methods still return a new object and leave the one they are called on unchanged, so keep using the value they return.

| Type | Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|---|
| `Cell` and every kind of cell | `with_source` | `set_source` | `withSource` | `setSource` |
| `Cell` and every kind of cell | `with_folded` | `set_folded` | `withFolded` | `setFolded` |
| `Document` | `with_cells` | `set_cells` | `withCells` | `setCells` |
| `Document` | `with_cell` | `set_cell` | `withCell` | `setCell` |
| `Document` | `with_suggestion` | `set_suggestion` | `withSuggestion` | `setSuggestion` |
| `PlotCell` | `with_title` | `set_title` | `withTitle` | `setTitle` |
| `PlotCell` | `with_overview` | `set_overview` | `withOverview` | `setOverview` |
| `PlotCell` | `with_nodes` | `set_nodes` | `withNodes` | `setNodes` |
| `PlotCell` | `with_node` | `set_node` | `withNode` | `setNode` |
| `PlotCell` | `with_edges` | `set_edges` | `withEdges` | `setEdges` |
| `PlotCell` | `with_concepts` | `set_concepts` | `withConcepts` | `setConcepts` |
| `PlotCell` | `with_characters` | `set_characters` | `withCharacters` | `setCharacters` |
| `PlotNode` | `with_story_word_range` | `set_story_word_range` | `withStoryWordRange` | `setStoryWordRange` |
| `PlotNode` | `with_timestamp` | `set_timestamp` | `withTimestamp` | `setTimestamp` |
| `PlotNode` | `with_place` | `set_place` | `withPlace` | `setPlace` |
| `PlotNode` | `with_characters` | `set_characters` | `withCharacters` | `setCharacters` |
| `PlotNode` | `with_summary` | `set_summary` | `withSummary` | `setSummary` |
| `CharacterCell` | `with_concepts` | `set_concepts` | `withConcepts` | `setConcepts` |
| `PlaceCell` | `with_parent` | `set_parent` | `withParent` | `setParent` |

Three names that begin the same way did not change: `Document.without_suggestion` (`withoutSuggestion`), the function `with_synchronized_passages` (`withSynchronizedPassages`), and the TypeScript-only `PlotCell.withNodeMovedTo`.

## Document parameters

`Document(...)`, `Document.from_cells(...)` and `Document.set_cells(...)` take their cells under the name `document_cells` (was `cells`). This matters only to Python callers that pass the cells by keyword; positional calls and all TypeScript calls are unaffected.

## `Cell` no longer has `source` or `folded`

This is the one change that is not a rename.

The general `Cell` type no longer declares `source` or `folded`. Every concrete kind of cell (`MarkdownCell`, `ChapterCell`, `PlotCell` and the rest) still has both, with the same values as before, so code that holds a concrete cell needs no change.

Code that reads either attribute from a general `Cell` must change. That is any cell taken from `Document.cells` or returned by `Document.cell_with_id` (`cellWithId`) whose kind the code has not checked. In TypeScript such code no longer compiles. In Python it still runs, because every concrete cell still has the attribute, but it no longer passes a type checker.

There are two ways to update it.

If the code handles only some kinds of cell, check the kind first:

```python
from authordoc.storydoc import cells

if isinstance(cell, cells.MarkdownCell):
    source = cell.source
```

```ts
import { MarkdownCell } from "authordoc/storydoc/cells/markdown_cell";

if (cell instanceof MarkdownCell) {
    const source = cell.source;
}
```

If the code handles every kind of cell, read the values from the cell's serialized text:

```python
from authordoc.storydoc import parser

cell_text = cell.serialize()
source = parser.deserialize_source(cell_text)
folded = parser.deserialize_folded(cell_text)
```

```ts
import { deserializeFolded, deserializeSource } from "authordoc/storydoc/parser";

const cellText = cell.serialize();
const source = deserializeSource(cellText);
const folded = deserializeFolded(cellText);
```

The serialized text does not keep newlines at the very start or end of `source`, so for a cell built by hand with such newlines this gives the `source` without them.

In TypeScript, a class of your own that extends `Cell` must now hold `source` and `folded` itself and call `super(uniqueId)` in place of `super(source, folded, uniqueId)`.

## Not listed

Private functions, constants and local variables were renamed as well. They are not part of the public interface, so no caller needs to change for them.
