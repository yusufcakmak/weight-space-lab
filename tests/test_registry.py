"""Check the public records without opening a held-out evaluation set."""
import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EvidenceRegistry(unittest.TestCase):
    def test_original_registration_bytes(self):
        pinned = {
            "phase4-panels-001.json": "da4ff4897373327320d1098f87666d914bacd151cfe6d26a22813a0accd56fa2",
            "phase4-anchor-002.json": "1cf02e049954723850d901f050d59eb397fb4450c213665e1fd77001bc14c85b",
            "null-controls-001.json": "302338ead95bbffccd32184168fe781b2de890a438d83b1a1f906f89eca95c1e",
        }
        for filename, expected in pinned.items():
            with self.subTest(filename=filename):
                blob = (ROOT / "registrations" / filename).read_bytes()
                self.assertEqual(hashlib.sha256(blob).hexdigest(), expected)

    def test_all_recounts_are_listed(self):
        index = (ROOT / "studies/README.md").read_text(encoding="utf-8")
        for script in (ROOT / "studies").glob("*/recount.py"):
            with self.subTest(study=script.parent.name):
                self.assertIn(f"]({script.parent.name}/)", index)
