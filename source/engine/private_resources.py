"""Explicit local private resource resolution; no public fallback."""
from pathlib import Path
import json
from .protected_storage import resolve_private_root

RESOURCES = {
    "inventory": "source/registry/r06_intake_inventory.json",
    "catalog": "source/registry/r06_music_candidates.json",
    "intent": "source/examples/intent.json",
}

def read_private_json(public_root, name, configured=None):
    if name not in RESOURCES:
        raise ValueError("UNKNOWN_PRIVATE_RESOURCE")
    root = resolve_private_root(public_root, configured)
    path = root
    for part in Path(RESOURCES[name]).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("PRIVATE_RESOURCE_SYMLINK")
    if root not in path.resolve().parents:
        raise ValueError("PRIVATE_RESOURCE_ESCAPE")
    if not path.is_file():
        raise ValueError("PRIVATE_RESOURCE_MISSING")
    return json.loads(path.read_text(encoding="utf-8"))
