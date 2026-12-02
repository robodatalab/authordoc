# Migrating to the canonical names

Many public names in `authordoc` were renamed to plain, conventional ones. A rename changes a name and nothing else, so updating a caller means replacing the old name with the new one.

Four changes in this release are not renames. Each has its own section:

- [Setters change the object in place](#setters-change-the-object-in-place)
- [`source` and `folded` are gone](#source-and-folded-are-gone)
- [Python cells are regular classes](#python-cells-are-regular-classes)
- [Suggestions moved onto the cell](#suggestions-moved-onto-the-cell)

Apart from those four, this document covers only the renames. It does not cover modules that moved or functions that were removed in the same release.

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

Every method named `with_…` (Python) or `with…` (TypeScript) that returned a copy with one value replaced is now named `set_…` or `set…`. These methods also changed what they do: see [Setters change the object in place](#setters-change-the-object-in-place).

| Type | Old (Python) | New (Python) | Old (TypeScript) | New (TypeScript) |
|---|---|---|---|---|
| `AboutCell` | `with_source` | `set_authors_bio` | `withSource` | `setAuthorsBio` |
| `BlurbCell` | `with_source` | `set_blurb_text` | `withSource` | `setBlurbText` |
| `ChapterCell` | `with_source` | `set_chapter_text` | `withSource` | `setChapterText` |
| `CharacterCell` | `with_source` | `set_backstory` | `withSource` | `setBackstory` |
| `DisclaimerCell` | `with_source` | `set_disclaimer_text` | `withSource` | `setDisclaimerText` |
| `DividerCell` | `with_source` | `set_divider_text` | `withSource` | `setDividerText` |
| `ImageCell` | `with_source` | `set_image_text` | `withSource` | `setImageText` |
| `MarkdownCell` | `with_source` | `set_markdown_text` | `withSource` | `setMarkdownText` |
| `NoteCell` | `with_source` | `set_note_text` | `withSource` | `setNoteText` |
| `PartCell` | `with_source` | `set_part_text` | `withSource` | `setPartText` |
| `PlaceCell` | `with_source` | `set_description` | `withSource` | `setDescription` |
| `RecapCell` | `with_source` | `set_recap_text` | `withSource` | `setRecapText` |
| `SalientConceptCell` | `with_source` | `set_description` | `withSource` | `setDescription` |
| `TableOfContentsCell` | `with_source` | `set_table_of_contents_text` | `withSource` | `setTableOfContentsText` |
| `TitlePageCell` | `with_source` | `set_title_page_text` | `withSource` | `setTitlePageText` |
| `UnknownCell` | `with_source` | `set_body_text` | `withSource` | `setBodyText` |
| `Cell` and every kind of cell | `with_folded` | `set_folded` | `withFolded` | `setFolded` |
| `Document` | `with_cells` | `set_cells` | `withCells` | `setCells` |
| `Document` | `with_cell` | `set_cell` | `withCell` | `setCell` |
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

Two names that begin the same way did not change: the function `with_synchronized_passages` (`withSynchronizedPassages`) and the TypeScript-only `PlotCell.withNodeMovedTo`. `Document.with_suggestion` and `Document.without_suggestion` were removed: see [Suggestions moved onto the cell](#suggestions-moved-onto-the-cell).

## Document parameters

`Document(...)`, `Document.from_cells(...)` and `Document.set_cells(...)` take their cells under the name `document_cells` (was `cells`). This matters only to Python callers that pass the cells by keyword; positional calls and all TypeScript calls are unaffected.

## Setters change the object in place

Every setter in the [Setters](#setters) table used to return a changed copy and leave its object alone. A setter now changes the object it is called on and returns nothing (`None` in Python, `void` in TypeScript). Code that uses the value a setter returns must change.

Before:

```python
new_cell = cell.with_source("She saw the open door.")
new_document = document.with_cell(new_cell)
```

```ts
const newCell = cell.withSource("She saw the open door.");
const newDocument = document.withCell(newCell);
```

Now, to get a changed document and keep the original:

```python
new_document = document.clone()
cell = new_document.cell_with_id("c1")
if isinstance(cell, cells.MarkdownCell):
    cell.set_markdown_text("She saw the open door.")
```

```ts
const newDocument = document.clone();
const cell = newDocument.cellWithId("c1");
if (cell instanceof MarkdownCell) {
    cell.setMarkdownText("She saw the open door.");
}
```

What follows from this:

- **`clone()` is new.** `Document`, every kind of cell and `PlotNode` have a `clone()` method that returns an independent copy. A cloned document holds clones of its cells, and a cloned plot holds clones of its events.
- **A document's cells can now change under it.** A cell taken from `Document.cells` or `Document.cell_with_id` (`cellWithId`) is the document's own cell, so calling a setter on it changes the document. Clone the document first if the original must stay as it was.
- **`set_cells` and `set_cell` keep the cells you pass.** They used to write the cells out and read them back, so the document held copies. Now the document holds the very objects passed in, and a later change to one of them changes the document.
- **Operations that are not setters still leave their arguments unchanged.** `AuthorDocDiff.apply`, `with_synchronized_passages` (`withSynchronizedPassages`), `move_section_up`, `move_section_down` and `remove_section` return a document and do not change the one passed to them.

The README lists every getter and setter under "Changing a document".

## `source` and `folded` are gone

No cell has the attributes `source` or `folded` any more, and no cell has `set_source` (`setSource`).

**`folded`** is now read with a method on every cell: replace `cell.folded` with `cell.get_folded()` (`cell.getFolded()`). `set_folded` (`setFolded`) is still on every cell.

**`source`** was the text written under the cell's marker. Each kind of cell now gives that text a name that says what it is. Replace `source` with the name in this table, `set_source` with `set_` followed by that name (the [Setters](#setters) table lists them), and the `source` keyword of the cell's constructor with the same name. Positional constructor calls are unaffected.

| Type | What the text is | Was `source` (Python) | Was `source` (TypeScript) |
|---|---|---|---|
| `AboutCell` | the author's bio | `authors_bio` | `authorsBio` |
| `BlurbCell` | the blurb | `blurb_text` | `blurbText` |
| `ChapterCell` | the text of the chapter | `chapter_text` | `chapterText` |
| `CharacterCell` | the character's backstory | `backstory` | `backstory` |
| `DisclaimerCell` | the disclaimer | `disclaimer_text` | `disclaimerText` |
| `DividerCell` | text written under the divider | `divider_text` | `dividerText` |
| `ImageCell` | text written under the image | `image_text` | `imageText` |
| `MarkdownCell` | the markdown text | `markdown_text` | `markdownText` |
| `NoteCell` | the note | `note_text` | `noteText` |
| `PartCell` | text written under the part's heading | `part_text` | `partText` |
| `PlaceCell` | the description of the place | `description` | `description` |
| `RecapCell` | the recap | `recap_text` | `recapText` |
| `SalientConceptCell` | the description of the concept | `description` | `description` |
| `TableOfContentsCell` | the written-out contents | `table_of_contents_text` | `tableOfContentsText` |
| `TitlePageCell` | text written under the title page | `title_page_text` | `titlePageText` |
| `UnknownCell` | the text under the marker | `body_text` | `bodyText` |

`PlotCell` has no such attribute and no setter for it. The text under its marker is written from its `overview` and its `nodes`: change those with `set_overview` and `set_nodes`.

The general `Cell` type has none of these attributes, so code that holds a general `Cell` must change as well. That is any cell taken from `Document.cells` or returned by `Document.cell_with_id` (`cellWithId`) whose kind the code has not checked. There are two ways to update it.

If the code handles only some kinds of cell, check the kind first and use that kind's name:

```python
from authordoc.storydoc import cells

if isinstance(cell, cells.MarkdownCell):
    markdown_text = cell.markdown_text
```

```ts
import { MarkdownCell } from "authordoc/storydoc/cells/markdown_cell";

if (cell instanceof MarkdownCell) {
    const markdownText = cell.markdownText;
}
```

If the code handles every kind of cell, read the text from the cell's serialized form:

```python
from authordoc.storydoc import parser

cell_text = cell.serialize()
text_under_marker = parser.deserialize_source(cell_text)
```

```ts
import { deserializeSource } from "authordoc/storydoc/parser";

const cellText = cell.serialize();
const textUnderMarker = deserializeSource(cellText);
```

The serialized form does not keep newlines at the very start or end of that text, so for a cell built by hand with such newlines this gives the text without them.

A class of your own that extends `Cell` must now hold its text and its `folded` flag itself and implement `get_folded` and `set_folded` (`getFolded`, `setFolded`). It gets `clone` from `Cell`. In Python it must call `super().__init__(unique_id)`. In TypeScript it must call `super(uniqueId)` in place of `super(source, folded, uniqueId)`.

## Python cells are regular classes

This section applies to Python only. Every kind of cell used to be a frozen dataclass and is now a regular class.

- **Dataclass helpers no longer work on a cell.** `dataclasses.replace(cell, ...)`, `dataclasses.fields(cell)` and `dataclasses.asdict(cell)` raise `TypeError`. Use the cell's setters, or `clone()`.
- **Cells cannot be hashed.** A cell can no longer be put in a `set` or used as a `dict` key. Use `cell.unique_id` as the key.
- **`==` still compares cells by value.** Two cells are equal when they are the same kind and serialize to the same text.
- **The id parameter of every cell's constructor is named `unique_id`** (was `_unique_id`). This matters only to callers that pass it by keyword.
- **`PlotNode` is still a dataclass, but no longer frozen.** Its setters change it in place, and it cannot be hashed either.

## Suggestions moved onto the cell

A suggestion used to be an object of its own. A document held it next to its cells and wrote it into the file as a block of change markers. A suggestion is now switched on for a cell, with four methods that every cell has, and everything that belonged to the old way was removed.

Before:

```python
suggestion_diff = diff.AuthorDocDiff.diff(document, suggested_document)
suggestion = suggestion_diff.to_suggestion("c1")
document.set_suggestion(suggestion)
```

```ts
const suggestionDiff = AuthorDocDiff.diff(document, suggestedDocument);
const suggestion = suggestionDiff.toSuggestion("c1");
document.setSuggestion(suggestion);
```

Now:

```python
cell = document.cell_with_id("c1")
if isinstance(cell, cells.MarkdownCell):
    cell.start_suggestion()
    cell.set_markdown_text("She saw the open door.")
```

```ts
const cell = document.cellWithId("c1");
if (cell instanceof MarkdownCell) {
    cell.startSuggestion();
    cell.setMarkdownText("She saw the open door.");
}
```

While the suggestion is on, the cell's getters return the changed values. `accept_suggestion()` (`acceptSuggestion()`) keeps the changes and `reject_suggestion()` (`rejectSuggestion()`) undoes them. The README describes the four methods under "Suggestions".

What was removed, and what to use in its place:

| Removed (Python) | Removed (TypeScript) | Use instead |
|---|---|---|
| `Suggestion`, `ChangeMarker`, and the module `authordoc.storydoc.suggestion` | `Suggestion`, `ChangeMarker`, and `authordoc/storydoc/suggestion` | the four methods on the cell |
| `Document.suggestions`, `Document.suggestion_for(cell_id)` | `Document.suggestions`, `Document.suggestionFor(cellId)` | `cell.has_suggestion()` (`cell.hasSuggestion()`) |
| `Document.set_suggestion(suggestion)`, earlier `with_suggestion` | `Document.setSuggestion(suggestion)`, earlier `withSuggestion` | `cell.start_suggestion()` (`cell.startSuggestion()`), then the cell's setters |
| `Document.without_suggestion(cell_id)` | `Document.withoutSuggestion(cellId)` | `cell.accept_suggestion()` or `cell.reject_suggestion()` (`acceptSuggestion`, `rejectSuggestion`) |
| the `suggestions` parameter of `Document(...)` and `Document.from_cells(...)` | the `suggestions` parameter of `new Document(...)` and `Document.fromCells(...)` | nothing: leave it out |
| `AuthorDocDiff.from_suggestion`, `AuthorDocDiff.to_suggestion` | `AuthorDocDiff.fromSuggestion`, `AuthorDocDiff.toSuggestion` | nothing |
| `CellSuggestionChanged`, `AuthorDocChangeVisitor.visit_cell_suggestion_changed` | `CellSuggestionChanged`, `AuthorDocChangeVisitor.visitCellSuggestionChanged` | nothing: delete that method from a visitor of your own |
| the `suggestion` field of `CellAdded` and `CellRemoved`, their third constructor argument | the same | nothing: leave it out |
| `serialize()` and `deserialize(text, cell_id)` on `AuthorDocChange` and on every change | `serialize()` and `deserialize(text, cellId)` on every change | nothing |
| `CELL_ADDED`, `CELL_REMOVED`, `CELLS_MOVED`, `CELL_HEADER_CHANGED`, `CELL_TEXT_CHANGED`, `CELL_SUGGESTION_CHANGED` | the same | nothing |
| `parser.SUGGESTION_MARKER`, `parser.CHANGE_MARKER` | `SUGGESTION_MARKER`, `CHANGE_MARKER` | nothing |

What follows from this:

- **A suggestion is written into the marker of its cell.** `Document.serialize()` and `Document.save()` write a cell that has a suggestion on with an attribute named `suggestion`, which holds the cell as it was when the suggestion started. Reading the document back switches the suggestion on again. The README shows the written form under "Suggestions".
- **`suggestion` is a reserved attribute name.** A cell's marker cannot use it for anything else, and `UnknownCell.attrs` does not list it.
- **A comment close inside an attribute is written escaped.** An attribute value that contains `-->` is now written with `--\>` in its place, so the marker stays one comment. It is read back as `-->`, and a file that has it unescaped is read as before.
- **A line break inside an attribute is written escaped.** An attribute value that contains a character that ends a line, other than a newline, is now written with `\u` and the four hex digits of the character in its place, for example `\u2028` for a line separator or `\u000d` for a carriage return, so the marker stays one line. It is read back as the character. A newline is written `\n` as before.
- **A suggestion block in a file written by an earlier version is read as text.** The `<!-- suggestion: ... -->` line and the `<!-- change: ... -->` lines under it become part of the text of the cell above them, and are written back as they were. They are comments, so they are not counted among the words of the story. To drop them, delete those lines from the file.
- **A suggestion covers the values of one cell.** The old kind could also carry the removal of a cell or a new order of the cells. The new kind cannot.
- **A change can no longer be written as text.** `AuthorDocDiff.diff`, `apply` and `invert` work as before. A suggestion that started or ended between two documents is reported as a `CellHeaderChanged` for its cell.
- **`Cell` implements `serialize` and `deserialize` itself.** A class of your own that extends `Cell` must implement `_serialize_impl` and the class method `_deserialize_impl` in Python, or `serializeImpl` and the static `deserializeImpl` in TypeScript, in place of `serialize` and `deserialize`. They write and read the cell without its suggestion. Callers still use `serialize` and `deserialize`.

## Not listed

Private functions, constants and local variables were renamed as well. They are not part of the public interface, so no caller needs to change for them.
