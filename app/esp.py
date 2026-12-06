"""Authorized dino telemetry parsing and 500 m filtering.

Input coordinates must be supplied by a server-approved mod/API/export.
This module never reads game memory or connects to game servers.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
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
    """Return valid dinos within radius, sorted nearest-first."""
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


def load_dino_feed(path: str | Path) -> tuple[tuple[float, float, float], list[DinoPosition]]:
    """Load a JSON feed exported by an authorized source.

    Schema:
      {"origin":{"x":0,"y":0,"z":0},
       "dinos":[{"name":"...", "species":"...", "x":10,"y":0,"z":20}]}
    """
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read telemetry JSON: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("origin"), dict):
        raise ValueError("Feed must contain an origin object")
    raw_origin = payload["origin"]
    try:
        origin = tuple(float(raw_origin[key]) for key in ("x", "y", "z"))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Origin must contain numeric x, y and z") from exc
    if not all(math.isfinite(v) for v in origin):
        raise ValueError("Origin coordinates must be finite")
    raw_dinos = payload.get("dinos")
    if not isinstance(raw_dinos, list):
        raise ValueError("Feed must contain a dinos array")

    dinos: list[DinoPosition] = []
    for index, item in enumerate(raw_dinos):
        if not isinstance(item, dict):
            raise ValueError(f"Dino entry {index} must be an object")
        try:
            dino = DinoPosition(
                name=str(item.get("name", f"Dino {index + 1}")),
                species=str(item.get("species", "Unknown")),
                x=float(item["x"]),
                y=float(item.get("y", 0)),
                z=float(item["z"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Dino entry {index} has invalid coordinates") from exc
        if not _valid_position(dino):
            raise ValueError(f"Dino entry {index} contains non-finite coordinates")
        dinos.append(dino)
    return origin, dinos
