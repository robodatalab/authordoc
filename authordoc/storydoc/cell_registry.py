from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from authordoc.storydoc import cell

ANY_KIND = "*"

_CellType = TypeVar("_CellType", bound=type[cell.Cell])

_registered_cell_types: dict[str, type[cell.Cell]] = {}


def register(kind: str) -> Callable[[_CellType], _CellType]:
    def register_cell_type(cell_type: _CellType) -> _CellType:
        _registered_cell_types[kind] = cell_type
        return cell_type

    return register_cell_type


def registered_cell_type(kind: str) -> type[cell.Cell] | None:
    any_kind_cell_type = _registered_cell_types.get(ANY_KIND)
    cell_type = _registered_cell_types.get(kind, any_kind_cell_type)
    return cell_type
