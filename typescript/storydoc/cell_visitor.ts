import type { AboutCell } from "./cells/about_cell";
import type { BlurbCell } from "./cells/blurb_cell";
import type { ChapterCell } from "./cells/chapter_cell";
import type { CharacterCell } from "./cells/character_cell";
import type { DisclaimerCell } from "./cells/disclaimer_cell";
import type { DividerCell } from "./cells/divider_cell";
import type { ImageCell } from "./cells/image_cell";
import type { MarkdownCell } from "./cells/markdown_cell";
import type { NoteCell } from "./cells/note_cell";
import type { PartCell } from "./cells/part_cell";
import type { PlaceCell } from "./cells/place_cell";
import type { PlotCell } from "./cells/plot_cell";
import type { RecapCell } from "./cells/recap_cell";
import type { SalientConceptCell } from "./cells/salient_concept_cell";
import type { TableOfContentsCell } from "./cells/table_of_contents_cell";
import type { TitlePageCell } from "./cells/title_page_cell";
import type { UnknownCell } from "./cells/unknown_cell";

export interface CellVisitor<Result> {
    visitMarkdown(cell: MarkdownCell): Result;
    visitChapter(cell: ChapterCell): Result;
    visitPart(cell: PartCell): Result;
    visitDivider(cell: DividerCell): Result;
    visitTitlePage(cell: TitlePageCell): Result;
    visitImage(cell: ImageCell): Result;
    visitTableOfContents(cell: TableOfContentsCell): Result;
    visitDisclaimer(cell: DisclaimerCell): Result;
    visitAbout(cell: AboutCell): Result;
    visitBlurb(cell: BlurbCell): Result;
    visitNote(cell: NoteCell): Result;
    visitRecap(cell: RecapCell): Result;
    visitSalientConcept(cell: SalientConceptCell): Result;
    visitPlot(cell: PlotCell): Result;
    visitCharacter(cell: CharacterCell): Result;
    visitPlace(cell: PlaceCell): Result;
    visitUnknown(cell: UnknownCell): Result;
}
