# Migrating to the canonical names

Many public names in `authordoc` were renamed to plain, conventional ones. Nothing about their behaviour changed: every entry below is a rename only, so updating a caller means replacing the old name with the new one.

This document covers the renames. It does not cover modules that moved or functions that were removed in the same release.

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

## Document parameters

`Document(...)`, `Document.from_cells(...)` and `Document.with_cells(...)` take their cells under the name `document_cells` (was `cells`). This matters only to Python callers that pass the cells by keyword; positional calls and all TypeScript calls are unaffected.

## Not listed

Private functions, constants and local variables were renamed as well. They are not part of the public interface, so no caller needs to change for them.
