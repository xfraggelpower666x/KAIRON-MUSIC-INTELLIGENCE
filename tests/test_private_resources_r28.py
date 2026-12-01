import json
import tempfile
import unittest
from pathlib import Path
from source.engine.private_resources import read_private_json

class PrivateResourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.public = base / "public"
        self.private = base / "private"
        self.public.mkdir()
        self.private.mkdir()

    def put(self, root, path, value):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value), encoding="utf-8")
        return target

    def test_catalog(self):
        self.put(self.private, "source/registry/r06_music_candidates.json", {"test": 1})
        self.assertEqual(read_private_json(self.public, "catalog", self.private), {"test": 1})

    def test_intent(self):
        self.put(self.private, "source/examples/intent.json", {"title": "synthetic"})
        self.assertEqual(read_private_json(self.public, "intent", self.private)["title"], "synthetic")

    def test_no_public_fallback(self):
        self.put(self.public, "source/registry/r06_music_candidates.json", {})
        with self.assertRaisesRegex(ValueError, "PRIVATE_RESOURCE_MISSING"):
            read_private_json(self.public, "catalog", self.private)

    def test_unknown_resource(self):
        with self.assertRaisesRegex(ValueError, "UNKNOWN_PRIVATE_RESOURCE"):
            read_private_json(self.public, "../secret", self.private)

    def test_symlink(self):
        outside = self.put(self.public, "outside.json", {})
        target = self.private / "source/registry/r06_music_candidates.json"
        target.parent.mkdir(parents=True)
        target.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "PRIVATE_RESOURCE_SYMLINK"):
            read_private_json(self.public, "catalog", self.private)
