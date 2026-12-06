from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from esp import DinoPosition, filter_dinos_within_radius, load_dino_feed


class EspDataTests(unittest.TestCase):
    def test_filters_at_500_metres_and_sorts_nearest_first(self) -> None:
        dinos = [
            DinoPosition("Far", "Stegosaurus", 501, 0),
            DinoPosition("Near", "Tenontosaurus", 30, 0, 40),
            DinoPosition("Edge", "Tyrannosaurus", 500, 0),
        ]
        result = filter_dinos_within_radius(dinos, (0, 0, 0))
        self.assertEqual([item.name for item, _ in result], ["Near", "Edge"])
        self.assertEqual(result[0][1], 50.0)
        self.assertEqual(result[1][1], 500.0)

    def test_uses_three_dimensional_distance(self) -> None:
        dino = DinoPosition("Above", "Pteranodon", 0, 0, 501)
        self.assertEqual(filter_dinos_within_radius([dino], (0, 0, 0)), [])

    def test_rejects_negative_radius(self) -> None:
        with self.assertRaises(ValueError):
            filter_dinos_within_radius([], (0, 0, 0), -1)

    def test_rejects_non_finite_origin_and_radius(self) -> None:
        with self.assertRaises(ValueError):
            filter_dinos_within_radius([], (0, float("nan"), 0))
        with self.assertRaises(ValueError):
            filter_dinos_within_radius([], (0, 0, 0), float("inf"))

    def test_loads_authorized_json_feed(self) -> None:
        payload = {
            "origin": {"x": 0, "y": 0, "z": 0},
            "dinos": [{"name": "Demo", "species": "Stegosaurus",
                       "x": 12, "y": 0, "z": 16}],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "feed.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            origin, dinos = load_dino_feed(path)
        self.assertEqual(origin, (0.0, 0.0, 0.0))
        self.assertEqual(dinos[0].name, "Demo")
        self.assertEqual(filter_dinos_within_radius(dinos, origin)[0][1], 20.0)

    def test_rejects_invalid_feed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text('{"dinos":[]}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dino_feed(path)

    def test_rejects_non_finite_dino_coordinates(self) -> None:
        payload = {
            "origin": {"x": 0, "y": 0, "z": 0},
            "dinos": [{"name": "Bad", "species": "Unknown",
                       "x": float("nan"), "y": 0, "z": 0}],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-coordinate.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dino_feed(path)


if __name__ == "__main__":
    unittest.main()
