"""Refresh installed workflow and adapter files, keeping files the project has edited."""

import difflib
import os
from pathlib import Path
import shutil
import tempfile

from sancor import manifest
from sancor.install import collect_files
from sancor.project import SancorError


def plan_update(root, harnesses):
    """Classify each bundled file as add, update, unchanged or kept. Nothing is written."""
    copies = collect_files(root, harnesses)
    record = manifest.load(root) or {}
    recorded = record.get("files", {})
    plan = {"add": [], "update": [], "unchanged": [], "kept": [], "obsolete": []}
    seen = set()
    for target, source in copies.items():
        name = target.relative_to(root).as_posix()
        seen.add(name)
        if not target.exists():
            plan["add"].append((name, target, source))
        elif target.is_symlink() or not target.is_file():
            plan["kept"].append((name, "not a regular file"))
        elif target.read_bytes() == source.read_bytes():
            plan["unchanged"].append((name, target, source))
        elif name not in recorded:
            plan["kept"].append((name, "not recorded by sancor; edited or from install.py"))
        elif manifest.file_digest(target) != recorded[name]:
            plan["kept"].append((name, "edited in this project"))
        else:
            plan["update"].append((name, target, source))
    plan["obsolete"] = sorted(set(recorded) - seen)
    return plan


def diff_for(name, target, source):
    old = target.read_bytes().decode("utf-8", errors="replace").splitlines(keepends=True)
    new = source.read_bytes().decode("utf-8", errors="replace").splitlines(keepends=True)
    return "".join(difflib.unified_diff(old, new, f"a/{name}", f"b/{name}"))


def report(plan, out):
    for name, target, source in plan["update"]:
        out(diff_for(name, target, source).rstrip("\n") or f"Changed (binary) {name}")
    for name, _, _ in plan["add"]:
        out(f"+ add {name}")
    for name, reason in plan["kept"]:
        out(f"= keep {name} ({reason})")
    for name in plan["obsolete"]:
        out(f"? no longer bundled, left in place: {name}")
    out(
        f"{len(plan['add'])} to add, {len(plan['update'])} to update, "
        f"{len(plan['kept'])} kept, {len(plan['unchanged'])} unchanged."
    )


def apply(root, harnesses, plan):
    record = manifest.load(root) or {}
    files = dict(record.get("files", {}))
    for name, _, _ in plan["unchanged"]:
        files[name] = manifest.file_digest(root / name)
    for name, target, source in plan["add"] + plan["update"]:
        target.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.")
        with os.fdopen(descriptor, "wb") as output, source.open("rb") as input_file:
            shutil.copyfileobj(input_file, output)
        os.chmod(temporary, source.stat().st_mode & 0o777)
        Path(temporary).replace(target)
        files[name] = manifest.file_digest(target)
    manifest.save(root, harnesses, files)
    return len(plan["add"]) + len(plan["update"])


def confirm(plan, assume_yes, prompt=None):
    if assume_yes:
        return True
    if not (plan["add"] or plan["update"]):
        return False
    try:
        answer = (prompt or input)("Apply these changes? [y/N] ")
    except EOFError:
        raise SancorError("No terminal to confirm on. Review the diff, then re-run with --yes.")
    return answer.strip().lower() in ("y", "yes")


def check_recorded(root):
    record = manifest.load(root)
    if record is None:
        raise SancorError(
            "No sancor manifest in this project. Run `sancor init --keep <path>` for any "
            "file you edited, or `sancor init` in a project without edits, first."
        )
    return record

