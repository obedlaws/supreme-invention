"""The record sancor keeps of what it wrote, used by `sancor update` to tell edits apart.

Path: `.sancor/manifest.json` at the project root. Each entry holds the SHA-256 of the
content sancor wrote. A file whose content no longer matches its entry was edited by
the project.
"""

import hashlib
import json
from pathlib import Path

from sancor import __version__
from sancor.assets import workflow_version


MANIFEST = Path(".sancor") / "manifest.json"


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(root):
    path = Path(root) / MANIFEST
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save(root, harnesses, files):
    """Write the manifest atomically. `files` maps project-relative paths to SHA-256 digests."""
    path = Path(root) / MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "sancor_version": __version__,
        "workflow_version": workflow_version(),
        "harnesses": sorted(harnesses),
        "files": dict(sorted(files.items())),
    }
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
