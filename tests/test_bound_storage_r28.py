import tempfile
import unittest
from pathlib import Path
from source.engine.protected_storage import storage_paths, revalidate_bound_paths

class BoundStorageRegression(unittest.TestCase):
    def test_late_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            public, private = root / "public", root / "private"
            public.mkdir()
            private.mkdir()
            runtime, evidence = storage_paths(public, private)
            runtime.mkdir(parents=True)
            revalidate_bound_paths(public, runtime, evidence)
            (runtime / "late").symlink_to(public, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "SYMLINK"):
                revalidate_bound_paths(public, runtime, evidence)

    def test_replaced_runtime_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            public, private = root / "public", root / "private"
            public.mkdir()
            private.mkdir()
            runtime, evidence = storage_paths(public, private)
            runtime.parent.mkdir()
            runtime.symlink_to(public, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "PATH_ESCAPE"):
                revalidate_bound_paths(public, runtime, evidence)
