from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import settings


class SettingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "settings.json"
        self.patch = patch("settings.settings_path", return_value=self.path)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_defaults_when_file_missing(self) -> None:
        self.assertEqual(settings.load_settings(), {"confirm_launch": True})

    def test_save_and_load(self) -> None:
        settings.save_settings({"confirm_launch": False})
        self.assertFalse(settings.load_settings()["confirm_launch"])

    def test_invalid_json_falls_back_to_defaults(self) -> None:
        self.path.write_text("{", encoding="utf-8")
        self.assertEqual(settings.load_settings(), {"confirm_launch": True})


if __name__ == "__main__":
    unittest.main()
