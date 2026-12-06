import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from updater import UpdateError, _version_tuple  # noqa: E402


class VersionParsingTests(unittest.TestCase):
    def test_plain_version(self):
        self.assertEqual(_version_tuple("1.2.3"), (1, 2, 3))

    def test_tag_version(self):
        self.assertEqual(_version_tuple("v2.0.1"), (2, 0, 1))

    def test_rejects_invalid_version(self):
        with self.assertRaises(UpdateError):
            _version_tuple("latest")


if __name__ == "__main__":
    unittest.main()
