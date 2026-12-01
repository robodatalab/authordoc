import type { AboutCell } from "../storydoc/cells/about_cell";
import type { BlurbCell } from "../storydoc/cells/blurb_cell";
import type { CellVisitor } from "../storydoc/cell_visitor";
import type { ChapterCell } from "../storydoc/cells/chapter_cell";
import type { CharacterCell } from "../storydoc/cells/character_cell";
import type { DisclaimerCell } from "../storydoc/cells/disclaimer_cell";
import type { DividerCell } from "../storydoc/cells/divider_cell";
import type { ImageCell } from "../storydoc/cells/image_cell";
import type { MarkdownCell } from "../storydoc/cells/markdown_cell";
import type { NoteCell } from "../storydoc/cells/note_cell";
import type { PartCell } from "../storydoc/cells/part_cell";
import type { PlaceCell } from "../storydoc/cells/place_cell";
import type { PlotCell } from "../storydoc/cells/plot_cell";
import type { RecapCell } from "../storydoc/cells/recap_cell";
import type { SalientConceptCell } from "../storydoc/cells/salient_concept_cell";
import type { StoryWordRange } from "../storydoc/cells/story_word_range";
import type { TableOfContentsCell } from "../storydoc/cells/table_of_contents_cell";
import type { TitlePageCell } from "../storydoc/cells/title_page_cell";
import type { UnknownCell } from "../storydoc/cells/unknown_cell";

export class AnnotatedPassage {
    constructor(
        readonly passageId: string,
        readonly storyWordRange: StoryWordRange,
    ) {}
}

export class AnnotatedPassages {
    constructor(
        readonly title: string,
        readonly description: string,
        readonly passages: readonly AnnotatedPassage[],
    ) {}
}

export class AnnotatedPassagesOf implements CellVisitor<AnnotatedPassages | null> {
    visitSalientConcept(cell: SalientConceptCell): AnnotatedPassages {
        const passages = cell.references.map(
            (reference) =>
                new AnnotatedPassage(
                    reference.referenceId,
                    reference.storyWordRange,
                ),
        );
        return new AnnotatedPassages(cell.title, cell.source, passages);
    }

    // Only an event that story text tells has a passage.
    visitPlot(cell: PlotCell): AnnotatedPassages {
        const passages = cell.nodes.flatMap((node) =>
            node.storyWordRange === null
                ? []
                : [new AnnotatedPassage(node.nodeId, node.storyWordRange)],
        );
        return new AnnotatedPassages(cell.title, cell.overview, passages);
    }

    visitMarkdown(_cell: MarkdownCell): null {
        return null;
    }

    visitChapter(_cell: ChapterCell): null {
        return null;
    }

    visitPart(_cell: PartCell): null {
        return null;
    }

    visitDivider(_cell: DividerCell): null {
        return null;
    }

    visitTitlePage(_cell: TitlePageCell): null {
        return null;
    }

    visitImage(_cell: ImageCell): null {
        return null;
    }

    visitTableOfContents(_cell: TableOfContentsCell): null {
        return null;
    }

    visitDisclaimer(_cell: DisclaimerCell): null {
        return null;
    }

    visitAbout(_cell: AboutCell): null {
        return null;
    }

    visitBlurb(_cell: BlurbCell): null {
        return null;
    }

    visitNote(_cell: NoteCell): null {
        return null;
    }

    visitRecap(_cell: RecapCell): null {
        return null;
    }

    visitCharacter(_cell: CharacterCell): null {
        return null;
    }

    visitPlace(_cell: PlaceCell): null {
        return null;
    }

    visitUnknown(_cell: UnknownCell): null {
        return null;
    }
}
