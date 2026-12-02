from __future__ import annotations

import re
from uuid import uuid4

ATTRIBUTE_PATTERN = re.compile(r'([A-Za-z0-9][A-Za-z0-9_-]*)\s*=\s*"((?:[^"\\]|\\.)*)"')

MARKER = re.compile(r"^<!--\s*cell:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*(.*?)\s*-->\s*$")

FOLDED = "folded"
TRUE = "true"

_UNIQUE_ID = "id"

_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"

_LINE_BREAK = re.compile("[\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]")
_ESCAPE = re.compile(r"\\(?:u([0-9a-fA-F]{4})|(.))", flags=re.DOTALL)


def serialize_cell(
    kind: str, unique_id: str, attributes: dict[str, str], folded: bool, source: str
) -> str:
    folded_attributes = {FOLDED: TRUE} if folded else {}
    marker_attributes = {_UNIQUE_ID: unique_id, **attributes, **folded_attributes}
    serialized_attributes = "".join(
        f' {name}="{escape_attribute_value(value)}"'
        for name, value in marker_attributes.items()
    )
    marker = f"<!-- cell: {kind}{serialized_attributes} -->"
    if source == "":
        return marker
    text = "\n".join([marker, "", source])
    return text


def deserialize_kind(text: str) -> str:
    marker_match = _marker_match(text)
    kind = marker_match.group(1)
    return kind


def deserialize_attributes(text: str) -> dict[str, str]:
    marker_attributes = _marker_attributes(text)
    attributes = {
        name: value
        for name, value in marker_attributes.items()
        if name not in (_UNIQUE_ID, FOLDED)
    }
    return attributes


def deserialize_unique_id(text: str) -> str:
    marker_attributes = _marker_attributes(text)
    unique_id = marker_attributes.get(_UNIQUE_ID, "") or str(uuid4())
    return unique_id


def deserialize_folded(text: str) -> bool:
    marker_attributes = _marker_attributes(text)
    folded = marker_attributes.get(FOLDED, "") == TRUE
    return folded


def deserialize_source(text: str) -> str:
    lines = text.split("\n")
    body = "\n".join(lines[1:])
    source = body.strip("\n")
    return source


def _marker_match(text: str) -> re.Match[str]:
    lines = text.split("\n", 1)
    marker = lines[0]
    marker_match = MARKER.match(marker)
    if marker_match is None:
        raise ValueError(f'No cell is written as "{marker}"')
    return marker_match


def _marker_attributes(text: str) -> dict[str, str]:
    marker_match = _marker_match(text)
    serialized_attributes = marker_match.group(2)
    marker_attributes = parse_attributes(serialized_attributes)
    return marker_attributes


def split_comments(lines: list[str], line_indices: list[int]) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    content_line_indices: list[int] = []
    in_comment = False

    for line, index in zip(lines, line_indices):
        # A comment may open on one line and close on another, and one never
        # closed runs to the end, so a line is only known by what came above it.
        line_has_comment = in_comment
        content_parts: list[str] = []
        remaining_text = line

        while remaining_text:
            if in_comment:
                comment_end = remaining_text.find(_COMMENT_CLOSE)
                if comment_end < 0:
                    break
                in_comment = False
                remaining_text = remaining_text[comment_end + len(_COMMENT_CLOSE) :]
            else:
                comment_start = remaining_text.find(_COMMENT_OPEN)
                if comment_start < 0:
                    content_parts.append(remaining_text)
                    break
                content_parts.append(remaining_text[:comment_start])
                line_has_comment = True
                in_comment = True
                remaining_text = remaining_text[comment_start + len(_COMMENT_OPEN) :]

        # Prose standing beside a comment is still prose; only a line the comment
        # left nothing of is a comment line. A blank line the author wrote is not.
        if line_has_comment and not "".join(content_parts).strip():
            if content_line_indices:
                ranges.append((content_line_indices[0], content_line_indices[-1]))
                content_line_indices = []
        else:
            content_line_indices.append(index)

    if content_line_indices:
        ranges.append((content_line_indices[0], content_line_indices[-1]))

    return ranges


def parse_attributes(text: str) -> dict[str, str]:
    return {name: _unescape_attribute_value(value) for name, value in ATTRIBUTE_PATTERN.findall(text)}


def escape_attribute_value(value: str) -> str:
    escaped_value = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("-->", "--\\>")
    value_on_one_line = _LINE_BREAK.sub(_escape_line_break, escaped_value)
    return value_on_one_line


def _escape_line_break(line_break: re.Match[str]) -> str:
    character = line_break.group(0)
    code = ord(character)
    return f"\\u{code:04x}"


def _unescape_attribute_value(value: str) -> str:
    unescaped_value = _ESCAPE.sub(_unescape_character, value)
    return unescaped_value


def _unescape_character(escape: re.Match[str]) -> str:
    hex_code = escape.group(1)
    if hex_code is not None:
        code = int(hex_code, 16)
        character = chr(code)
        return character
    escaped = escape.group(2)
    if escaped == "n":
        return "\n"
    return escaped
