"""Locate the bundled workflow, skill and harness assets.

An installed sancor package carries its assets under `sancor/assets/`. A
checkout of this repository has them at the repository root instead, so the
package falls back to that layout when run from source.
"""

from functools import lru_cache
import hashlib
from pathlib import Path


ASSET_DIRS = ("workflow", "skills", "harnesses")
HARNESSES = ("claude-code", "opencode", "codex", "pi", "antigravity")


def assets_root():
    package = Path(__file__).resolve().parent
    bundled = package / "assets"
    if all((bundled / name).is_dir() for name in ASSET_DIRS):
        return bundled
    checkout = package.parent.parent
    if all((checkout / name).is_dir() for name in ASSET_DIRS):
        return checkout
    raise FileNotFoundError("sancor assets are missing from this installation")


@lru_cache(maxsize=None)
def workflow_version():
    """A short digest of the bundled workflow files, so any change shows as a new version."""
    root = assets_root()
    digest = hashlib.sha256()
    for path in sorted((root / "workflow").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            digest.update(path.relative_to(root).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:12]
