import type { AboutCell } from "../storydoc/cells/about_cell";
import type { CellVisitor } from "../storydoc/cell_visitor";
import type { ChapterCell } from "../storydoc/cells/chapter_cell";
import type { CharacterCell } from "../storydoc/cells/character_cell";
import type { DisclaimerCell } from "../storydoc/cells/disclaimer_cell";
import type { ImageCell } from "../storydoc/cells/image_cell";
import type { PartCell } from "../storydoc/cells/part_cell";
import type { PlaceCell } from "../storydoc/cells/place_cell";
import type { PlotCell, PlotEdge } from "../storydoc/cells/plot_cell";
import type { RecapCell } from "../storydoc/cells/recap_cell";
import type {
    SalientConceptCell,
    SalientConceptReference,
} from "../storydoc/cells/salient_concept_cell";
import type { TitlePageCell } from "../storydoc/cells/title_page_cell";
import type { UnknownCell } from "../storydoc/cells/unknown_cell";

// What an attribute says when the answer to it is no.
export const NO = "no";

export const FULL_PAGE = "full-page";

export const UNIQUE_ID = "id";
export const FOLDED = "folded";
export const TRUE = "true";

export const TITLE = "title";
export const SUBTITLE = "subtitle";
export const AUTHOR = "author";
export const PUBLISHER = "publisher";
export const DATE = "date";
export const VERSION = "version";
export const ISBN = "isbn";
export const COVER_DESIGNER = "cover-designer";
export const LANGUAGE = "language";
export const SRC = "src";
export const KDP = "kdp";
export const WEBSITE = "website";
export const SUBSTACK = "substack";
export const PORTRAIT = "portrait";
export const DOCUMENTS = "documents";

export const SALIENT_CONCEPT_REFERENCES = "words";

export const PLOT_NODES = "nodes";
export const PLOT_EDGES = "edges";
export const PLOT_CONCEPTS = "concepts";
export const PLOT_CHARACTERS = "characters";

export const CHARACTER_CONCEPTS = "concepts";

export const PLACE_PARENT = "parent";

function withoutTheOnesNothingIsSaidAbout(
    attributes: Record<string, string>,
): Record<string, string> {
    const said = Object.entries(attributes).filter(([, value]) => value !== "");
    return Object.fromEntries(said);
}

function writtenSalientConceptReferences(
    references: readonly SalientConceptReference[],
): string {
    return references
        .map(
            (reference) =>
                `${reference.referenceId}:${reference.storyWordRange.cellId}:${reference.storyWordRange.start}-${reference.storyWordRange.end}`,
        )
        .join(", ");
}

function writtenPlotEdges(edges: readonly PlotEdge[]): string {
    return edges
        .map((edge) => `${edge.edgeId}:${edge.fromNodeId}>${edge.toNodeId}`)
        .join(", ");
}

function writtenCellIds(cellIds: readonly string[]): string {
    const written = cellIds.join(", ");
    return written;
}

export class MarkerAttributes implements CellVisitor<Record<string, string>> {
    visitMarkdown(): Record<string, string> {
        return {};
    }

    visitChapter(cell: ChapterCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({ [TITLE]: cell.title });
    }

    visitPart(cell: PartCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({ [TITLE]: cell.title });
    }

    visitDivider(): Record<string, string> {
        return {};
    }

    visitTitlePage(cell: TitlePageCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({
            [TITLE]: cell.title,
            [SUBTITLE]: cell.subtitle,
            [AUTHOR]: cell.author,
            [PUBLISHER]: cell.publisher,
            [DATE]: cell.date,
            [VERSION]: cell.version,
            [ISBN]: cell.isbn,
            [COVER_DESIGNER]: cell.coverDesigner,
            [LANGUAGE]: cell.language,
        });
    }

    visitImage(cell: ImageCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({
            [SRC]: cell.src,
            [FULL_PAGE]: cell.fullPage ? "" : NO,
        });
    }

    visitTableOfContents(): Record<string, string> {
        return {};
    }

    visitDisclaimer(cell: DisclaimerCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({ [TITLE]: cell.title });
    }

    visitAbout(cell: AboutCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({
            [KDP]: cell.kdp,
            [WEBSITE]: cell.website,
            [SUBSTACK]: cell.substack,
            [PORTRAIT]: cell.portrait,
        });
    }

    visitBlurb(): Record<string, string> {
        return {};
    }

    visitNote(): Record<string, string> {
        return {};
    }

    visitRecap(cell: RecapCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({
            [DOCUMENTS]: cell.documents,
        });
    }

    visitSalientConcept(cell: SalientConceptCell): Record<string, string> {
        const references = writtenSalientConceptReferences(cell.references);
        return withoutTheOnesNothingIsSaidAbout({
            [TITLE]: cell.title,
            [SALIENT_CONCEPT_REFERENCES]: references,
        });
    }

    // A plot's events are its body; its marker says only its title, its edges,
    // the concepts it references and the characters it follows.
    visitPlot(cell: PlotCell): Record<string, string> {
        const edges = writtenPlotEdges(cell.edges);
        const concepts = writtenCellIds(cell._concepts);
        const characters = writtenCellIds(cell._characters);
        return withoutTheOnesNothingIsSaidAbout({
            [TITLE]: cell.title,
            [PLOT_EDGES]: edges,
            [PLOT_CONCEPTS]: concepts,
            [PLOT_CHARACTERS]: characters,
        });
    }

    visitCharacter(cell: CharacterCell): Record<string, string> {
        const concepts = writtenCellIds(cell._concepts);
        return withoutTheOnesNothingIsSaidAbout({
            [TITLE]: cell.title,
            [CHARACTER_CONCEPTS]: concepts,
        });
    }

    visitPlace(cell: PlaceCell): Record<string, string> {
        return withoutTheOnesNothingIsSaidAbout({
            [TITLE]: cell.title,
            [PLACE_PARENT]: cell._parent,
        });
    }

    visitUnknown(cell: UnknownCell): Record<string, string> {
        return { ...cell.attrs };
    }
}
