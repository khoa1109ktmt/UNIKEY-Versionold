from __future__ import annotations

import unittest

from esp import DinoPosition, filter_dinos_within_radius


class EspDataTests(unittest.TestCase):
    def test_filters_at_500_metres_and_sorts_nearest_first(self) -> None:
        dinos = [
            DinoPosition("Far", "Stegosaurus", 501, 0),
            DinoPosition("Near", "Tenontosaurus", 30, 40),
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


if __ (name) == "__main__":
    unittest.main()
