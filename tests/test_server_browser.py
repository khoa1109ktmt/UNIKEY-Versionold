from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server_browser


class ServerFavoritesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file = Path(self.temp.name) / "server_favorites.json"
        self.patch = patch("server_browser._data_file", return_value=self.file)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_add_and_deduplicate_case_insensitively(self) -> None:
        self.assertEqual(server_browser.add_favorite("  Evrima EU  "), ["Evrima EU"])
        self.assertEqual(server_browser.add_favorite("evrima eu"), ["Evrima EU"])
        self.assertEqual(server_browser.load_favorites(), ["Evrima EU"])

    def test_remove_favorite(self) -> None:
        server_browser.add_favorite("Test Server")
        self.assertEqual(server_browser.remove_favorite("test server"), [])
        self.assertEqual(server_browser.load_favorites(), [])

    def test_reject_empty_or_control_characters(self) -> None:
        for value in ("", "  ", "bad\\nname"):
            with self.subTest(value=value), self.assertRaises(server_browser.ServerBrowserError):
                server_browser.add_favorite(value)


if __name__ == "__main__":
    unittest.main()
