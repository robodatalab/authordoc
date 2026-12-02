from __future__ import annotations

import re
from collections.abc import Sequence
from uuid import uuid4

from authordoc.parser import marker_attributes
from authordoc.parser import written_attributes
from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import suggestion

_UNIQUE_ID = "id"
FOLDED = "folded"
_TRUE = "true"

_MARKER = re.compile(r"^<!--\s*cell:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*(.*?)\s*-->\s*$")

_SUGGESTION_MARKER = re.compile(r"^<!--\s*suggestion:\s*(.*?)\s*-->\s*$")

_CHANGE_MARKER = re.compile(r"^<!--\s*change:\s*([a-z]+)\s*(.*?)\s*-->\s*$")

_SALIENT_CONCEPT_REFERENCE = re.compile(r"^\s*(?:([^:\s]+):)?([^:\s]+):(\d+)-(\d+)\s*$")

_PLOT_NODE = re.compile(r"^\s*([^:\s]+):([^:\s]+):(\d+)-(\d+)\s*$")
_PLOT_EDGE = re.compile(r"^\s*([^:\s]+):([^>\s]+)>(\S+)\s*$")

_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"


def parse(text: str) -> list[cell.Cell]:
    parsed_cells: list[cell.Cell] = []
    kind = cells.MARKDOWN
    attrs: dict[str, str] = {}
    body: list[str] = []
    first = 0
    unique_id = ""
    folded = False
    opened = False

    def close() -> None:
        # `serialize` strips blank lines off both ends of a cell's text, so
        # the lines it occupies are the ones between the outermost non-blank ones.
        written = [i for i, line in enumerate(body) if line != ""]
        source = "\n".join(body).strip("\n")
        # A marker opens a cell, so the run of text above the first one belongs
        # to no cell and is dropped — as the editor's reader drops it.
        if opened:
            at = (first + written[0], first + written[-1]) if written else None
            c = cell_from_marker(kind, dict(attrs), source, folded, at, unique_id)
            parsed_cells.append(c)

    # Split on "\n" alone, as the editor's reader does: a form feed or a
    # U+2028 is a character the author wrote, not a line the document has.
    for index, line in enumerate(text.split("\n")):
        if _SUGGESTION_MARKER.match(line):
            close()
            opened = False
            body = []
            continue
        marker = _MARKER.match(line)
        if not marker:
            body.append(line)
            continue
        close()
        opened = True
        kind = marker.group(1)
        attrs = written_attributes.attributes_in(marker.group(2))
        unique_id = attrs.pop(_UNIQUE_ID, "") or str(uuid4())
        folded = attrs.pop(FOLDED, "") == _TRUE
        body = []
        first = index + 1
    close()
    return parsed_cells


def parse_suggestions(text: str) -> list[suggestion.Suggestion]:
    suggestions: list[suggestion.Suggestion] = []
    cell_id: str | None = None
    change_markers: list[suggestion.ChangeMarker] = []

    def close() -> None:
        nonlocal cell_id, change_markers
        if cell_id is not None:
            suggestion_read = suggestion.Suggestion(cell_id, change_markers)
            suggestions.append(suggestion_read)
        cell_id = None
        change_markers = []

    for line in text.split("\n"):
        suggestion_marker = _SUGGESTION_MARKER.match(line)
        if suggestion_marker:
            close()
            suggestion_said = suggestion_marker.group(1)
            attrs = written_attributes.attributes_in(suggestion_said)
            cell_id = attrs.get(_UNIQUE_ID, "")
            continue
        change_marker_read = _CHANGE_MARKER.match(line)
        if change_marker_read and cell_id is not None:
            change_written = change_marker_read.group(1)
            change_said = change_marker_read.group(2)
            attrs = written_attributes.attributes_in(change_said)
            change_marker = suggestion.ChangeMarker(change_written, attrs)
            change_markers.append(change_marker)
            continue
        if line.strip():
            close()
    close()
    return suggestions


def serialize(document_cells: Sequence[cell.Cell], suggestions: Sequence[suggestion.Suggestion]) -> str:
    out: list[str] = []
    for c in document_cells:
        marker = marker_for(c)
        out.append(marker)
        out.append("")
        if c.source:
            out.append(c.source)
            out.append("")
        suggestion_of_the_cell = next((held for held in suggestions if held.cell_id == c.unique_id), None)
        if suggestion_of_the_cell is not None:
            suggestion_lines = suggestion_of_the_cell.lines()
            out.extend(suggestion_lines)
            out.append("")
    cell_ids = [c.unique_id for c in document_cells]
    suggestions_for_no_cell = [held for held in suggestions if held.cell_id not in cell_ids]
    for suggestion_for_no_cell in suggestions_for_no_cell:
        suggestion_lines = suggestion_for_no_cell.lines()
        out.extend(suggestion_lines)
        out.append("")
    serialized = "\n".join(out)
    return serialized


def cell_of_kind(kind: str) -> cell.Cell:
    unique_id = str(uuid4())
    return cell_from_marker(kind, {}, "", False, None, unique_id)


def _salient_concept_references_in(written: str) -> list[cells.SalientConceptReference]:
    references: list[cells.SalientConceptReference] = []
    for written_reference in written.split(","):
        read_reference = _SALIENT_CONCEPT_REFERENCE.match(written_reference)
        if read_reference is None:
            continue
        reference_id = read_reference.group(1) or str(uuid4())
        cell_id = read_reference.group(2)
        start = int(read_reference.group(3))
        end = int(read_reference.group(4))
        story_word_range = cells.StoryWordRange(cell_id, start, end)
        reference = cells.SalientConceptReference(reference_id, story_word_range)
        references.append(reference)
    return references


def _plot_nodes_in(written: str) -> list[cells.PlotNode]:
    nodes: list[cells.PlotNode] = []
    for written_node in written.split(","):
        read_node = _PLOT_NODE.match(written_node)
        if read_node is None:
            continue
        cell_id = read_node.group(2)
        start = int(read_node.group(3))
        end = int(read_node.group(4))
        story_word_range = cells.StoryWordRange(cell_id, start, end)
        node = cells.PlotNode(read_node.group(1), story_word_range)
        nodes.append(node)
    return nodes


def _plot_edges_in(written: str) -> list[cells.PlotEdge]:
    edges: list[cells.PlotEdge] = []
    for written_edge in written.split(","):
        read_edge = _PLOT_EDGE.match(written_edge)
        if read_edge is None:
            continue
        edge = cells.PlotEdge(read_edge.group(1), read_edge.group(2), read_edge.group(3))
        edges.append(edge)
    return edges


def _cell_ids_in(written: str) -> list[str]:
    parts = [written_concept.strip() for written_concept in written.split(",")]
    concepts = [concept_id for concept_id in parts if concept_id]
    return concepts


def cell_from_marker(
    kind: str,
    attrs: dict[str, str],
    source: str,
    folded: bool,
    at: tuple[int, int] | None,
    unique_id: str,
) -> cell.Cell:
    if kind == cells.MARKDOWN:
        return cells.MarkdownCell(source, folded, at, unique_id)
    if kind == cells.CHAPTER:
        return cells.ChapterCell(attrs.get(marker_attributes.TITLE, ""), source, folded, at, unique_id)
    if kind == cells.PART:
        return cells.PartCell(attrs.get(marker_attributes.TITLE, ""), source, folded, at, unique_id)
    if kind == cells.DIVIDER:
        return cells.DividerCell(source, folded, at, unique_id)
    if kind == cells.TITLE_PAGE:
        return cells.TitlePageCell(
            attrs.get(marker_attributes.TITLE, ""),
            attrs.get(marker_attributes.SUBTITLE, ""),
            attrs.get(marker_attributes.AUTHOR, ""),
            attrs.get(marker_attributes.PUBLISHER, ""),
            attrs.get(marker_attributes.DATE, ""),
            attrs.get(marker_attributes.VERSION, ""),
            attrs.get(marker_attributes.ISBN, ""),
            attrs.get(marker_attributes.COVER_DESIGNER, ""),
            attrs.get(marker_attributes.LANGUAGE, ""),
            source,
            folded,
            at,
            unique_id,
        )
    if kind == cells.IMAGE:
        return cells.ImageCell(
            attrs.get(marker_attributes.SRC, ""),
            attrs.get(marker_attributes.FULL_PAGE) != marker_attributes.NO,
            source,
            folded,
            at,
            unique_id,
        )
    if kind == cells.TABLE_OF_CONTENTS:
        return cells.TableOfContentsCell(source, folded, at, unique_id)
    if kind == cells.DISCLAIMER:
        return cells.DisclaimerCell(attrs.get(marker_attributes.TITLE, ""), source, folded, at, unique_id)
    if kind == cells.ABOUT:
        return cells.AboutCell(
            attrs.get(marker_attributes.KDP, ""),
            attrs.get(marker_attributes.WEBSITE, ""),
            attrs.get(marker_attributes.SUBSTACK, ""),
            attrs.get(marker_attributes.PORTRAIT, ""),
            source,
            folded,
            at,
            unique_id,
        )
    if kind == cells.BLURB:
        return cells.BlurbCell(source, folded, at, unique_id)
    if kind == cells.NOTE:
        return cells.NoteCell(source, folded, at, unique_id)
    if kind == cells.RECAP:
        return cells.RecapCell(attrs.get(marker_attributes.DOCUMENTS, ""), source, folded, at, unique_id)
    if kind == cells.SALIENT_CONCEPT:
        references = _salient_concept_references_in(
            attrs.get(marker_attributes.SALIENT_CONCEPT_REFERENCES, "")
        )
        return cells.SalientConceptCell(
            attrs.get(marker_attributes.TITLE, ""), references, source, folded, at, unique_id
        )
    if kind == cells.PLOT:
        edges = _plot_edges_in(attrs.get(marker_attributes.PLOT_EDGES, ""))
        concepts = _cell_ids_in(attrs.get(marker_attributes.PLOT_CONCEPTS, ""))
        characters = _cell_ids_in(attrs.get(marker_attributes.PLOT_CHARACTERS, ""))
        # A plot written before plots had events keeps its nodes in its marker
        # and its overview in its body; it is written back with events.
        if marker_attributes.PLOT_NODES in attrs:
            nodes = _plot_nodes_in(attrs[marker_attributes.PLOT_NODES])
            return cells.PlotCell(
                attrs.get(marker_attributes.TITLE, ""),
                nodes,
                edges,
                source,
                folded,
                at,
                unique_id,
                concepts,
                characters,
            )
        return cells.PlotCell.from_body(
            attrs.get(marker_attributes.TITLE, ""), edges, source, folded, at, unique_id, concepts, characters
        )
    if kind == cells.CHARACTER:
        concepts = _cell_ids_in(attrs.get(marker_attributes.CHARACTER_CONCEPTS, ""))
        return cells.CharacterCell(attrs.get(marker_attributes.TITLE, ""), source, folded, at, unique_id, concepts)
    if kind == cells.PLACE:
        return cells.PlaceCell(
            attrs.get(marker_attributes.TITLE, ""), source, folded, at, unique_id, attrs.get(marker_attributes.PLACE_PARENT, "")
        )
    return cells.UnknownCell(kind, attrs, source, folded, at, unique_id)


def split_comments(lines: list[str], line_indices: list[int]) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    kept_indices: list[int] = []
    inside = False

    for line, index in zip(lines, line_indices):
        # A comment may open on one line and close on another, and one never
        # closed runs to the end, so a line is only known by what came above it.
        commented = inside
        remainder: list[str] = []
        rest = line

        while rest:
            if inside:
                close = rest.find(_COMMENT_CLOSE)
                if close < 0:
                    break
                inside = False
                rest = rest[close + len(_COMMENT_CLOSE) :]
            else:
                opened = rest.find(_COMMENT_OPEN)
                if opened < 0:
                    remainder.append(rest)
                    break
                remainder.append(rest[:opened])
                commented = True
                inside = True
                rest = rest[opened + len(_COMMENT_OPEN) :]

        # Prose standing beside a comment is still prose; only a line the comment
        # left nothing of is a comment line. A blank line the author wrote is not.
        if commented and not "".join(remainder).strip():
            if kept_indices:
                ranges.append((kept_indices[0], kept_indices[-1]))
                kept_indices = []
        else:
            kept_indices.append(index)

    if kept_indices:
        ranges.append((kept_indices[0], kept_indices[-1]))

    return ranges


def marker_attributes_for(c: cell.Cell) -> dict[str, str]:
    attributes: dict[str, str] = {}
    if isinstance(c, (cells.ChapterCell, cells.PartCell, cells.DisclaimerCell)):
        attributes = {marker_attributes.TITLE: c.title}
    if isinstance(c, cells.TitlePageCell):
        attributes = {
            marker_attributes.TITLE: c.title,
            marker_attributes.SUBTITLE: c.subtitle,
            marker_attributes.AUTHOR: c.author,
            marker_attributes.PUBLISHER: c.publisher,
            marker_attributes.DATE: c.date,
            marker_attributes.VERSION: c.version,
            marker_attributes.ISBN: c.isbn,
            marker_attributes.COVER_DESIGNER: c.cover_designer,
            marker_attributes.LANGUAGE: c.language,
        }
    if isinstance(c, cells.ImageCell):
        full_page = "" if c.full_page else marker_attributes.NO
        attributes = {marker_attributes.SRC: c.src, marker_attributes.FULL_PAGE: full_page}
    if isinstance(c, cells.AboutCell):
        attributes = {
            marker_attributes.KDP: c.kdp,
            marker_attributes.WEBSITE: c.website,
            marker_attributes.SUBSTACK: c.substack,
            marker_attributes.PORTRAIT: c.portrait,
        }
    if isinstance(c, cells.RecapCell):
        attributes = {marker_attributes.DOCUMENTS: c.documents}
    if isinstance(c, cells.SalientConceptCell):
        serialized_references = [
            f"{reference.reference_id}:{reference.story_word_range.cell_id}"
            f":{reference.story_word_range.start}-{reference.story_word_range.end}"
            for reference in c.references
        ]
        references = ", ".join(serialized_references)
        attributes = {
            marker_attributes.TITLE: c.title,
            marker_attributes.SALIENT_CONCEPT_REFERENCES: references,
        }
    if isinstance(c, cells.PlotCell):
        serialized_edges = [
            f"{edge.edge_id}:{edge.from_node_id}>{edge.to_node_id}" for edge in c.edges
        ]
        edges = ", ".join(serialized_edges)
        concepts = ", ".join(c.concept_ids)
        characters = ", ".join(c.character_ids)
        attributes = {
            marker_attributes.TITLE: c.title,
            marker_attributes.PLOT_EDGES: edges,
            marker_attributes.PLOT_CONCEPTS: concepts,
            marker_attributes.PLOT_CHARACTERS: characters,
        }
    if isinstance(c, cells.CharacterCell):
        concepts = ", ".join(c.concept_ids)
        attributes = {
            marker_attributes.TITLE: c.title,
            marker_attributes.CHARACTER_CONCEPTS: concepts,
        }
    if isinstance(c, cells.PlaceCell):
        attributes = {
            marker_attributes.TITLE: c.title,
            marker_attributes.PLACE_PARENT: c.parent_id,
        }
    if isinstance(c, cells.UnknownCell):
        unknown_attributes = dict(c.attrs)
        return unknown_attributes
    attributes_with_values = {name: value for name, value in attributes.items() if value != ""}
    return attributes_with_values


def marker_for(c: cell.Cell) -> str:
    attributes_of_the_kind = marker_attributes_for(c)
    folded = {FOLDED: _TRUE} if c.folded else {}
    written_attrs = {_UNIQUE_ID: c.unique_id, **attributes_of_the_kind, **folded}
    said = "".join(
        f' {name}="{written_attributes.written_attribute_value(value)}"'
        for name, value in written_attrs.items()
    )
    return f"<!-- cell: {c.kind}{said} -->"

