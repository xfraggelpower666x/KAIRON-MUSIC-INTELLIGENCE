"""R27.15 optional local storage binding; no connector or native authority."""
from pathlib import Path
import os

def resolve_private_root(public_root, configured=None):
    """Require an explicit external private workspace, never public-tree fallback."""
    value = configured if configured is not None else os.environ.get("KAIRON_PRIVATE_STORAGE_ROOT")
    if not value:
        raise ValueError("PRIVATE_STORAGE_NOT_CONFIGURED")
    root = Path(value).expanduser().resolve()
    public = Path(public_root).resolve()
    if root == public or public in root.parents or root in public.parents:
        raise ValueError("PRIVATE_STORAGE_OVERLAPS_PUBLIC")
    if not root.is_dir():
        raise ValueError("PRIVATE_STORAGE_NOT_AVAILABLE")
    return root

def storage_paths(public_root, configured=None):
    root = resolve_private_root(public_root, configured)
    runtime = (root / "source" / "runtime").resolve()
    evidence = (root / "source" / "evidence").resolve()
    if root not in runtime.parents or root not in evidence.parents:
        raise ValueError("PRIVATE_STORAGE_PATH_ESCAPE")
    validate_private_tree(runtime)
    validate_private_tree(evidence)
    return runtime, evidence

def validate_private_tree(root):
    """Reject symlinks in existing private storage descendants."""
    root = Path(root)
    if root.is_symlink():
        raise ValueError("PRIVATE_STORAGE_SYMLINK")
    if root.exists():
        for directory, dirs, files in os.walk(root, followlinks=False):
            for name in dirs + files:
                if (Path(directory) / name).is_symlink():
                    raise ValueError("PRIVATE_STORAGE_SYMLINK")

def revalidate_bound_paths(public_root, runtime, evidence):
    """Recheck bound storage before each operation; reject changed path identity."""
    runtime, evidence = Path(runtime), Path(evidence)
    root = runtime.parent.parent
    actual = storage_paths(public_root, root)
    if actual != (runtime, evidence):
        raise ValueError("PRIVATE_STORAGE_BINDING_CHANGED")
    return actual
