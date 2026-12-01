import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from source.engine.protected_storage import storage_paths

class ProtectedStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.public = self.root / "public"
        self.private = self.root / "private"
        self.public.mkdir()
        self.private.mkdir()

    def test_missing_binding(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "NOT_CONFIGURED"):
                storage_paths(self.public)

    def test_overlap(self):
        for path in (self.public, self.root, self.public / "private"):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "OVERLAPS_PUBLIC"):
                    storage_paths(self.public, path)

    def test_missing_directory(self):
        with self.assertRaisesRegex(ValueError, "NOT_AVAILABLE"):
            storage_paths(self.public, self.root / "missing")

    def test_isolation(self):
        runtime, evidence = storage_paths(self.public, self.private)
        self.assertEqual(runtime, self.private / "source/runtime")
        self.assertEqual(evidence, self.private / "source/evidence")
        runtime.mkdir(parents=True)
        (runtime / "synthetic.json").write_text("{}")
        self.assertFalse((self.public / "source").exists())

    def test_root_escape(self):
        (self.private / "source").symlink_to(self.public, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "PATH_ESCAPE"):
            storage_paths(self.public, self.private)

    def test_descendant_escape(self):
        runtime = self.private / "source/runtime"
        runtime.mkdir(parents=True)
        (runtime / "escape").symlink_to(self.public, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "SYMLINK"):
            storage_paths(self.public, self.private)

if __name__ == "__main__":
    unittest.main()
