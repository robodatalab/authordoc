from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from uuid import uuid4

from authordoc.storydoc import cell
from authordoc.storydoc import cells
from authordoc.storydoc import parser
from authordoc.storydoc import storydoc


PLOT = "plot"

# A plot's body is its overview and its events, written to a rigid schema, one
# element to a line:
#
#     <ol title="How Captain Varn gave her life to buy her daughter time.">
#     <li id="e1" timestamp="1.1" place="h1" characters="v1, d1" words="m1:412-468">Captain Varn watches the news with her daughter.</li>
#     <li id="e2" timestamp="1.2" place="c1" characters="v1">Varn is given command of the corvette.</li>
#     </ol>
#
# The attributes are written as a cell marker's are, and an event's summary is
# the rest of its line, up to the closing tag. The timestamps are a clock the
# whole manuscript shares, so a plot skips the moments nothing happens in it;
# `place` and `characters` are the ids of the place the event happens in and of
# the characters in it; and `words`
# are the id of the cell and the characters of its text that tell the event,
# once there are any.
_ATTRIBUTES = r'((?:\s+[A-Za-z0-9][A-Za-z0-9_-]*\s*=\s*"(?:[^"\\]|\\.)*")*)\s*'
_EVENTS_OPENING_TAG = re.compile(rf"^<ol{_ATTRIBUTES}>$")
_EVENT = re.compile(rf"^<li{_ATTRIBUTES}>(.*)</li>$")
_EVENTS_CLOSING_TAG = "</ol>"
_EVENT_WORDS = re.compile(r"^([^:\s]+):(\d+)-(\d+)$")

_OVERVIEW = "title"
_EVENT_ID = "id"
_TIMESTAMP = "timestamp"
_PLACE = "place"
_CHARACTERS = "characters"
_WORDS = "words"

_PLOT_TITLE = "title"
_PLOT_EDGES = "edges"
_PLOT_CONCEPTS = "concepts"
_PLOT_CHARACTERS = "characters"
_PLOT_LEGACY_NODES = "nodes"

_PLOT_EDGE = re.compile(r"^\s*([^:\s]+):([^>\s]+)>(\S+)\s*$")
_PLOT_LEGACY_NODE = re.compile(r"^\s*([^:\s]+):([^:\s]+):(\d+)-(\d+)\s*$")


@dataclass(frozen=True)
class PlotNode:
    node_id: str
    story_word_range: cells.StoryWordRange | None
    timestamp: str = ""
    place_id: str = ""
    character_ids: Sequence[str] = ()
    summary: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "character_ids", tuple(self.character_ids))

    def place(self, document: storydoc.Document) -> cells.PlaceCell | None:
        referenced_cell = document.cell_with_id(self.place_id)
        place = referenced_cell if isinstance(referenced_cell, cells.PlaceCell) else None
        return place

    def characters(self, document: storydoc.Document) -> list[cells.CharacterCell]:
        referenced_cells = [document.cell_with_id(character_id) for character_id in self.character_ids]
        characters = [referenced_cell for referenced_cell in referenced_cells if isinstance(referenced_cell, cells.CharacterCell)]
        return characters

    def with_story_word_range(self, story_word_range: cells.StoryWordRange | None) -> PlotNode:
        updated_node = replace(self, story_word_range=story_word_range)
        return updated_node

    def with_timestamp(self, timestamp: str) -> PlotNode:
        updated_node = replace(self, timestamp=timestamp)
        return updated_node

    def with_place(self, place: cells.PlaceCell | None) -> PlotNode:
        place_id = "" if place is None else place.unique_id
        updated_node = replace(self, place_id=place_id)
        return updated_node

    def with_characters(self, characters: Sequence[cells.CharacterCell]) -> PlotNode:
        character_ids = [character.unique_id for character in characters]
        updated_node = replace(self, character_ids=character_ids)
        return updated_node

    def with_summary(self, summary: str) -> PlotNode:
        updated_node = replace(self, summary=summary)
        return updated_node


@dataclass(frozen=True)
class PlotEdge:
    edge_id: str
    from_node_id: str
    to_node_id: str


@dataclass(frozen=True)
class PlotCell(cell.Cell):
    title: str = ""
    nodes: Sequence[PlotNode] = ()
    edges: Sequence[PlotEdge] = ()
    overview: str = ""
    folded: bool = False
    _unique_id: str = field(default_factory=lambda: str(uuid4()))
    # The ids of the salient concepts the plot references.
    concept_ids: Sequence[str] = ()
    character_ids: Sequence[str] = ()

    def __post_init__(self) -> None:
        # Kept as tuples, whatever sequences they come as, so that no one changes
        # them in place.
        object.__setattr__(self, "nodes", tuple(self.nodes))
        object.__setattr__(self, "edges", tuple(self.edges))
        object.__setattr__(self, "concept_ids", tuple(self.concept_ids))
        object.__setattr__(self, "character_ids", tuple(self.character_ids))

    @property
    def source(self) -> str:  # type: ignore[override]
        return serialize_plot_body(self.overview, self.nodes)

    @classmethod
    def from_body(
        cls,
        title: str,
        edges: list[PlotEdge],
        body: str,
        folded: bool,
        unique_id: str,
        concepts: list[str],
        characters: list[str],
    ) -> PlotCell:
        """The plot whose body is `body`: its overview and events read from it."""
        overview, nodes = deserialize_plot_body(body)
        return cls(title, nodes, edges, overview, folded, unique_id, concepts, characters)

    def get_node_by_id(self, node_id: str) -> PlotNode:
        for node in self.nodes:
            if node.node_id == node_id:
                return node
        raise KeyError(node_id)

    def inbound_edges(self, node: PlotNode) -> list[PlotEdge]:
        """The plot's edges that lead to `node`, in the plot's order."""
        inbound = [edge for edge in self.edges if edge.to_node_id == node.node_id]
        return inbound

    def outbound_edges(self, node: PlotNode) -> list[PlotEdge]:
        """The plot's edges that leave `node`, in the plot's order."""
        outbound = [edge for edge in self.edges if edge.from_node_id == node.node_id]
        return outbound

    def concepts(self, document: storydoc.Document) -> list[cells.SalientConceptCell]:
        """The salient concepts of `document` the plot references, in the order it
        references them; a concept the document no longer has is left out."""
        referenced_cells = [document.cell_with_id(concept_id) for concept_id in self.concept_ids]
        concepts = [referenced_cell for referenced_cell in referenced_cells if isinstance(referenced_cell, cells.SalientConceptCell)]
        return concepts

    def with_source(self, source: str) -> PlotCell:
        overview, nodes = deserialize_plot_body(source)
        return replace(self, overview=overview, nodes=nodes)

    def with_folded(self, folded: bool) -> PlotCell:
        return replace(self, folded=folded)

    def with_overview(self, overview: str) -> PlotCell:
        return replace(self, overview=overview)

    def with_title(self, title: str) -> PlotCell:
        updated_plot = replace(self, title=title)
        return updated_plot

    def with_nodes(self, nodes: Sequence[PlotNode]) -> PlotCell:
        updated_plot = replace(self, nodes=nodes)
        return updated_plot

    def with_node(self, node: PlotNode) -> PlotCell:
        """The plot with `node` in place of its event of the same id."""
        nodes = [node if existing_node.node_id == node.node_id else existing_node for existing_node in self.nodes]
        updated_plot = replace(self, nodes=nodes)
        return updated_plot

    def with_edges(self, edges: Sequence[PlotEdge]) -> PlotCell:
        updated_plot = replace(self, edges=edges)
        return updated_plot

    def with_concepts(self, concepts: Sequence[cells.SalientConceptCell]) -> PlotCell:
        """The plot referencing `concepts`, in their order."""
        concept_ids = [concept.unique_id for concept in concepts]
        updated_plot = replace(self, concept_ids=concept_ids)
        return updated_plot

    def characters(self, document: storydoc.Document) -> list[cells.CharacterCell]:
        referenced_cells = [document.cell_with_id(character_id) for character_id in self.character_ids]
        characters = [referenced_cell for referenced_cell in referenced_cells if isinstance(referenced_cell, cells.CharacterCell)]
        return characters

    def with_characters(self, characters: Sequence[cells.CharacterCell]) -> PlotCell:
        character_ids = [character.unique_id for character in characters]
        updated_plot = replace(self, character_ids=character_ids)
        return updated_plot

    def serialize(self) -> str:
        serialized_edges = [
            f"{edge.edge_id}:{edge.from_node_id}>{edge.to_node_id}" for edge in self.edges
        ]
        edges = ", ".join(serialized_edges)
        concepts = ", ".join(self.concept_ids)
        characters = ", ".join(self.character_ids)
        all_attributes = {
            _PLOT_TITLE: self.title,
            _PLOT_EDGES: edges,
            _PLOT_CONCEPTS: concepts,
            _PLOT_CHARACTERS: characters,
        }
        attributes = {name: value for name, value in all_attributes.items() if value != ""}
        text = parser.serialize_cell(
            PLOT, self.unique_id, attributes, self.folded, self.source
        )
        return text

    @classmethod
    def deserialize(cls, text: str) -> PlotCell:
        attributes = parser.deserialize_attributes(text)
        source = parser.deserialize_source(text)
        folded = parser.deserialize_folded(text)
        unique_id = parser.deserialize_unique_id(text)
        title = attributes.get(_PLOT_TITLE, "")
        serialized_edges = attributes.get(_PLOT_EDGES, "")
        edges = _deserialize_edges(serialized_edges)
        serialized_concept_ids = attributes.get(_PLOT_CONCEPTS, "")
        concept_ids = _deserialize_cell_ids(serialized_concept_ids)
        serialized_character_ids = attributes.get(_PLOT_CHARACTERS, "")
        character_ids = _deserialize_cell_ids(serialized_character_ids)
        if _PLOT_LEGACY_NODES in attributes:
            serialized_legacy_nodes = attributes[_PLOT_LEGACY_NODES]
            legacy_nodes = _deserialize_legacy_nodes(serialized_legacy_nodes)
            legacy_plot = cls(
                title,
                legacy_nodes,
                edges,
                source,
                folded,
                unique_id,
                concept_ids,
                character_ids,
            )
            return legacy_plot
        plot = cls.from_body(
            title, edges, source, folded, unique_id, concept_ids, character_ids
        )
        return plot


def serialize_plot_body(overview: str, nodes: Sequence[PlotNode]) -> str:
    """A plot's body as the schema writes it; nothing at all for a plot with
    neither an overview nor events."""
    if overview == "" and not nodes:
        return ""
    opening_tag = f"<ol{_serialize_attributes([(_OVERVIEW, overview)])}>"
    events = [_serialize_event(node) for node in nodes]
    return "\n".join([opening_tag, *events, _EVENTS_CLOSING_TAG])


def deserialize_plot_body(body: str) -> tuple[str, list[PlotNode]]:
    """The overview and the events a plot's body holds. A body that is not a list
    of events — one written before plots had events, or one never given any — is
    all overview."""
    lines = [line.strip() for line in body.split("\n")]
    lines = [line for line in lines if line != ""]
    opening_tag_match = _EVENTS_OPENING_TAG.match(lines[0]) if lines else None
    if opening_tag_match is None:
        return body, []
    overview = parser.parse_attributes(opening_tag_match.group(1)).get(_OVERVIEW, "")
    nodes: list[PlotNode] = []
    for line in lines[1:]:
        if line == _EVENTS_CLOSING_TAG:
            break
        event = _EVENT.match(line)
        if event is None:
            continue
        node = _deserialize_event(event.group(1), event.group(2))
        nodes.append(node)
    return overview, nodes


def _deserialize_event(serialized_attributes: str, summary: str) -> PlotNode:
    attributes = parser.parse_attributes(serialized_attributes)
    node_id = attributes.get(_EVENT_ID) or str(uuid4())
    words = _EVENT_WORDS.match(attributes.get(_WORDS, ""))
    story_word_range = (
        None
        if words is None
        else cells.StoryWordRange(words.group(1), int(words.group(2)), int(words.group(3)))
    )
    stripped_character_ids = [
        character_id.strip() for character_id in attributes.get(_CHARACTERS, "").split(",")
    ]
    character_ids = [character_id for character_id in stripped_character_ids if character_id]
    return PlotNode(
        node_id,
        story_word_range,
        attributes.get(_TIMESTAMP, ""),
        attributes.get(_PLACE, ""),
        character_ids,
        summary.strip(),
    )


def _serialize_event(node: PlotNode) -> str:
    words = (
        ""
        if node.story_word_range is None
        else f"{node.story_word_range.cell_id}:{node.story_word_range.start}-{node.story_word_range.end}"
    )
    character_ids = ", ".join(node.character_ids)
    attributes = _serialize_attributes(
        [
            (_EVENT_ID, node.node_id),
            (_TIMESTAMP, node.timestamp),
            (_PLACE, node.place_id),
            (_CHARACTERS, character_ids),
            (_WORDS, words),
        ]
    )
    # An event is one line, so a summary is too.
    summary = re.sub(r"\s*\n\s*", " ", node.summary)
    return f"<li{attributes}>{summary}</li>"


def _serialize_attributes(attributes: list[tuple[str, str]]) -> str:
    return "".join(
        f' {name}="{parser.escape_attribute_value(value)}"'
        for name, value in attributes
        if value != ""
    )


def _deserialize_edges(serialized_edges: str) -> list[PlotEdge]:
    edges: list[PlotEdge] = []
    for serialized_edge in serialized_edges.split(","):
        edge_match = _PLOT_EDGE.match(serialized_edge)
        if edge_match is None:
            continue
        edge_id = edge_match.group(1)
        from_node_id = edge_match.group(2)
        to_node_id = edge_match.group(3)
        edge = PlotEdge(edge_id, from_node_id, to_node_id)
        edges.append(edge)
    return edges


def _deserialize_legacy_nodes(serialized_nodes: str) -> list[PlotNode]:
    nodes: list[PlotNode] = []
    for serialized_node in serialized_nodes.split(","):
        node_match = _PLOT_LEGACY_NODE.match(serialized_node)
        if node_match is None:
            continue
        node_id = node_match.group(1)
        cell_id = node_match.group(2)
        start = int(node_match.group(3))
        end = int(node_match.group(4))
        story_word_range = cells.StoryWordRange(cell_id, start, end)
        node = PlotNode(node_id, story_word_range)
        nodes.append(node)
    return nodes


def _deserialize_cell_ids(serialized_cell_ids: str) -> list[str]:
    stripped_cell_ids = [cell_id.strip() for cell_id in serialized_cell_ids.split(",")]
    cell_ids = [cell_id for cell_id in stripped_cell_ids if cell_id]
    return cell_ids
