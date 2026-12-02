# authordoc
.author documents sdk

`authordoc` reads, changes and writes `.author` story documents. It ships as a Python package and a TypeScript package with the same operations. Each example below shows both.

## Changing a document

A document holds cells, and both are changed in place:

- A **setter** changes the object it is called on and returns nothing.
- A **getter** reads the current value.
- **`clone()`** gives an independent copy. To keep a document as it was, clone it and change the clone.

### Reading and writing a document

| Operation | Python | TypeScript |
|---|---|---|
| Read a document from text | `storydoc.Document.deserialize(text)` | `Document.deserialize(text)` |
| Read a document from a file | `storydoc.Document.load(path)` | not available |
| Write a document to text | `document.serialize()` | `document.serialize()` |
| Write a document back to its file | `document.save()` | not available |

### Reading the cells of a document

| Operation | Python | TypeScript |
|---|---|---|
| The cells, in their order | `document.cells` | `document.cells` |
| The cell with an id, if there is one | `document.cell_with_id(cell_id)` | `document.cellWithId(cellId)` |
| The first cell of a type and kind, if there is one | `document.get_cell(cell_type, kind)` | `document.getCell(cellType, kind)` |
| The suggestions | `document.suggestions` | `document.suggestions` |
| The suggestion for a cell, if there is one | `document.suggestion_for(cell_id)` | `document.suggestionFor(cellId)` |

`document.cells` is a new list each time, so adding to it or removing from it does not change the document. The cells in it are the document's own cells: changing one of them changes the document.

### Changing the cells of a document

| Operation | Python | TypeScript |
|---|---|---|
| Replace all the cells | `document.set_cells(cells)` | `document.setCells(cells)` |
| Replace the cell that has the same id | `document.set_cell(cell)` | `document.setCell(cell)` |
| Set the suggestion for a cell | `document.set_suggestion(suggestion)` | `document.setSuggestion(suggestion)` |
| Get a new document without a cell's suggestion | `document.without_suggestion(cell_id)` | `document.withoutSuggestion(cellId)` |

- `set_cells` keeps the cells in the order given. A cell left out is removed, and so is its suggestion.
- `set_cell` does nothing when the document has no cell with that id.
- `set_suggestion` replaces the suggestion the cell already had. It raises `ValueError` (Python) or throws an `Error` (TypeScript) when the document has no cell with the suggestion's id.
- `without_suggestion` is the one operation here that does not change the document it is called on. It returns a new document.

### Changing a cell

Every cell, whatever its kind, has these operations:

| Operation | Python | TypeScript |
|---|---|---|
| The id of the cell (cannot be changed) | `cell.unique_id` | `cell.uniqueId` |
| Whether the cell is folded | `cell.get_folded()` | `cell.getFolded()` |
| Fold or unfold the cell | `cell.set_folded(folded)` | `cell.setFolded(folded)` |
| An independent copy of the cell | `cell.clone()` | `cell.clone()` |
| The cell as it is written in the file | `cell.serialize()` | `cell.serialize()` |

Each kind of cell adds getters and setters for its own values. A cell taken from a document is a general `Cell`, which has only the operations above, so check its kind before using these.

The first 16 rows are the text written under the cell's marker. It has a different name in each kind, one that says what that text is.

| Type | Value | Read (Python) | Set (Python) | Read (TypeScript) | Set (TypeScript) |
|---|---|---|---|---|---|
| `AboutCell` | the author's bio | `authors_bio` | `set_authors_bio(authors_bio)` | `authorsBio` | `setAuthorsBio(authorsBio)` |
| `BlurbCell` | the blurb | `blurb_text` | `set_blurb_text(blurb_text)` | `blurbText` | `setBlurbText(blurbText)` |
| `ChapterCell` | the text of the chapter | `chapter_text` | `set_chapter_text(chapter_text)` | `chapterText` | `setChapterText(chapterText)` |
| `CharacterCell` | the character's backstory | `backstory` | `set_backstory(backstory)` | `backstory` | `setBackstory(backstory)` |
| `DisclaimerCell` | the disclaimer | `disclaimer_text` | `set_disclaimer_text(disclaimer_text)` | `disclaimerText` | `setDisclaimerText(disclaimerText)` |
| `DividerCell` | text written under the divider | `divider_text` | `set_divider_text(divider_text)` | `dividerText` | `setDividerText(dividerText)` |
| `ImageCell` | text written under the image | `image_text` | `set_image_text(image_text)` | `imageText` | `setImageText(imageText)` |
| `MarkdownCell` | the markdown text | `markdown_text` | `set_markdown_text(markdown_text)` | `markdownText` | `setMarkdownText(markdownText)` |
| `NoteCell` | the note | `note_text` | `set_note_text(note_text)` | `noteText` | `setNoteText(noteText)` |
| `PartCell` | text written under the part's heading | `part_text` | `set_part_text(part_text)` | `partText` | `setPartText(partText)` |
| `PlaceCell` | the description of the place | `description` | `set_description(description)` | `description` | `setDescription(description)` |
| `RecapCell` | the recap | `recap_text` | `set_recap_text(recap_text)` | `recapText` | `setRecapText(recapText)` |
| `SalientConceptCell` | the description of the concept | `description` | `set_description(description)` | `description` | `setDescription(description)` |
| `TableOfContentsCell` | the written-out contents | `table_of_contents_text` | `set_table_of_contents_text(table_of_contents_text)` | `tableOfContentsText` | `setTableOfContentsText(tableOfContentsText)` |
| `TitlePageCell` | text written under the title page | `title_page_text` | `set_title_page_text(title_page_text)` | `titlePageText` | `setTitlePageText(titlePageText)` |
| `UnknownCell` | the text under the marker | `body_text` | `set_body_text(body_text)` | `bodyText` | `setBodyText(bodyText)` |
| `PlotCell` | title | `title` | `set_title(title)` | `title` | `setTitle(title)` |
| `PlotCell` | overview | `overview` | `set_overview(overview)` | `overview` | `setOverview(overview)` |
| `PlotCell` | all events | `nodes` | `set_nodes(nodes)` | `nodes` | `setNodes(nodes)` |
| `PlotCell` | one event, by its id | `get_node_by_id(node_id)` | `set_node(node)` | `getNodeById(nodeId)` | `setNode(node)` |
| `PlotCell` | edges between events | `edges` | `set_edges(edges)` | `edges` | `setEdges(edges)` |
| `PlotCell` | salient concepts | `concepts(document)` | `set_concepts(concepts)` | `concepts(document)` | `setConcepts(concepts)` |
| `PlotCell` | characters | `characters(document)` | `set_characters(characters)` | `characters(document)` | `setCharacters(characters)` |
| `PlotNode` (an event) | the words that tell it | `story_word_range` | `set_story_word_range(story_word_range)` | `storyWordRange` | `setStoryWordRange(storyWordRange)` |
| `PlotNode` | timestamp | `timestamp` | `set_timestamp(timestamp)` | `timestamp` | `setTimestamp(timestamp)` |
| `PlotNode` | place | `place(document)` | `set_place(place)` | `place(document)` | `setPlace(place)` |
| `PlotNode` | characters | `characters(document)` | `set_characters(characters)` | `characters(document)` | `setCharacters(characters)` |
| `PlotNode` | summary | `summary` | `set_summary(summary)` | `summary` | `setSummary(summary)` |
| `CharacterCell` | salient concepts | `concepts(document)` | `set_concepts(concepts)` | `concepts(document)` | `setConcepts(concepts)` |
| `PlaceCell` | parent place | `parent(document)` | `set_parent(parent)` | `parent(document)` | `setParent(parent)` |

A `PlotCell` has no value for the text under its marker: that text is written from its overview and its events, so change those instead. `set_node` puts the event in place of the plot's event with the same id. `set_place` and `set_parent` accept no place (`None` in Python, `null` in TypeScript) to clear the value.

```python
from authordoc.storydoc import cells

cell = document.cell_with_id("c1")
if isinstance(cell, cells.MarkdownCell):
    cell.set_markdown_text("She saw the open door.")
    cell.set_folded(True)
```

```ts
import { MarkdownCell } from "authordoc/storydoc/cells/markdown_cell";

const cell = document.cellWithId("c1");
if (cell instanceof MarkdownCell) {
    cell.setMarkdownText("She saw the open door.");
    cell.setFolded(true);
}
```

### Cloning

| Operation | Python | TypeScript |
|---|---|---|
| Clone a document and every cell in it | `document.clone()` | `document.clone()` |
| Clone one cell | `cell.clone()` | `cell.clone()` |
| Clone one event of a plot | `node.clone()` | `node.clone()` |

Cloning goes all the way down: a cloned document holds clones of its cells, and a cloned plot holds clones of its events. Nothing done to a clone changes the original, and nothing done to the original changes the clone.

### Suggestions

A suggestion catches the changes made to one cell, so that they can be accepted or rejected later. It is switched on for a cell, and while it is on the cell's getters and setters work exactly as they do without it: getters return the changed values, and setters keep changing them.

| Operation | Python | TypeScript |
|---|---|---|
| Start catching the changes made to a cell | `cell.start_suggestion()` | `cell.startSuggestion()` |
| Whether a suggestion is on | `cell.has_suggestion()` | `cell.hasSuggestion()` |
| Keep the changes made since the start | `cell.accept_suggestion()` | `cell.acceptSuggestion()` |
| Undo the changes made since the start | `cell.reject_suggestion()` | `cell.rejectSuggestion()` |

- Accepting and rejecting both switch the suggestion off.
- Starting a suggestion on a cell that already has one changes nothing: rejecting still takes the cell back to what it was at the first start.
- Rejecting a cell that has no suggestion changes nothing.
- A change made to an event of a plot is caught by the plot's suggestion.
- `clone()` carries the suggestion, so a clone can be accepted or rejected on its own.

```python
from authordoc.storydoc import cells

cell = document.cell_with_id("c1")
if isinstance(cell, cells.MarkdownCell):
    cell.start_suggestion()
    cell.set_markdown_text("She saw the open door.")
    cell.reject_suggestion()
```

```ts
import { MarkdownCell } from "authordoc/storydoc/cells/markdown_cell";

const cell = document.cellWithId("c1");
if (cell instanceof MarkdownCell) {
    cell.startSuggestion();
    cell.setMarkdownText("She saw the open door.");
    cell.rejectSuggestion();
}
```

A suggestion started this way is kept in memory only. `serialize()` and `save()` write the cell's current values and nothing about the suggestion, so a document that is saved and read again comes back with the changes kept and no suggestion on. Applying a diff with `apply` has the same effect on the document it returns. Accept or reject before saving.

These are separate from the suggestions stored in a document's file, which are read with `document.suggestions`.

### Tracking changes

To change a document and know what changed, clone it, change the clone, and take the diff between the two:

```python
from authordoc import diff
from authordoc.storydoc import cells
from authordoc.storydoc import storydoc

document = storydoc.Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n')
new_document = document.clone()
cell = new_document.cell_with_id("c1")
if isinstance(cell, cells.MarkdownCell):
    cell.set_markdown_text("She saw the open door.")

document_diff = diff.AuthorDocDiff.diff(document, new_document)
```

```ts
import { AuthorDocDiff } from "authordoc/diff";
import { Document } from "authordoc/storydoc";
import { MarkdownCell } from "authordoc/storydoc/cells/markdown_cell";

const document = Document.deserialize('<!-- cell: markdown id="c1" -->\n\nShe saw the door.\n');
const newDocument = document.clone();
const cell = newDocument.cellWithId("c1");
if (cell instanceof MarkdownCell) {
    cell.setMarkdownText("She saw the open door.");
}

const documentDiff = AuthorDocDiff.diff(document, newDocument);
```

The diff lists the changes that turn the first document into the second. Two operations use it afterwards:

| Operation | Python | TypeScript |
|---|---|---|
| Get a new document with the changes made | `document_diff.apply(document)` | `documentDiff.apply(document)` |
| Get the diff that undoes the changes | `document_diff.invert()` | `documentDiff.invert()` |

`apply` does not change the document passed to it. It returns a new one.
