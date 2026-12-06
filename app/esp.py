"""Safe ESP data-processing prototype.

This module only processes coordinates supplied by an explicitly authorized
external data source. It does not inspect game memory, connect to game servers,
inject into the game, or discover hidden entities.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True)
class DinoPosition:
    """A dino position in a caller-defined local metre coordinate system."""

    name: str
    species: str
    x: float
    y: float
    z: float = 0.0


def _valid_position(item: DinoPosition) -> bool:
    return (
        isinstance(item.name, str)
        and isinstance(item.species, str)
        and all(math.isfinite(value) for value in (item.x, item.y, item.z))
    )


def filter_dinos_within_radius(
    dinos: Iterable[DinoPosition],
    origin: tuple[float, float, float],
    radius_m: float = 500.0,
) -> list[tuple[DinoPosition, float]]:
    """Return valid dinos within radius, sorted nearest-first.

    Coordinates must come from a permitted telemetry/mod/API source and use
    the same metre-based coordinate system as origin.
    """
    if len(origin) != 3 or not all(math.isfinite(v) for v in origin):
        raise ValueError("origin must contain three finite coordinates")
    if not math.isfinite(radius_m) or radius_m < 0:
        raise ValueError("radius_m must be a finite non-negative number")

    found: list[tuple[DinoPosition, float]] = []
    ox, oy, oz = origin
    for dino in dinos:
        if not _valid_position(dino):
            continue
        distance = math.sqrt(
            (dino.x - ox) ** 2 + (dino.y - oy) ** 2 + (dino.z - oz) ** 2
        )
        if distance <= radius_m:
            found.append((dino, distance))
    return sorted(found, key=lambda pair: pair[1])
