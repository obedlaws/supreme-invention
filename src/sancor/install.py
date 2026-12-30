"""Copy shared workflow files and selected harness templates into a project."""

import os
from pathlib import Path
import shutil

from sancor.assets import assets_root


def collect_files(project, harnesses, source=None):
    source = Path(source) if source else assets_root()
    copies = {}
    roots = [(source / "workflow", project / "workflow")]
    if "claude-code" in harnesses:
        roots.append((source / "skills", project / ".claude" / "skills"))
    if any(harness != "claude-code" for harness in harnesses):
        roots.append((source / "skills", project / ".agents" / "skills"))
    for harness in harnesses:
        adapter = source / "harnesses" / harness
        roots.extend([
            (adapter / "project", project),
            (adapter / "README.md", project / "workflow" / "harnesses" / f"{harness}.md"),
        ])

    for root, destination in roots:
        if not root.exists():
            raise ValueError(f"Missing installation source {root}")
        files = [root] if root.is_file() else sorted(
            path for path in root.rglob("*") if path.is_file()
            and "__pycache__" not in path.parts
        )
        for path in files:
            target = destination if root.is_file() else destination / path.relative_to(root)
            if target in copies and copies[target].read_bytes() != path.read_bytes():
                raise ValueError(f"Conflicting templates for {target.relative_to(project)}")
            copies[target] = path
    return copies


def install(project, harnesses, dry_run, keep=(), source=None, out=print):
    """Install templates and return the project-relative paths that were written or would be."""
    if not project.is_dir():
        raise ValueError(f"Project directory does not exist: {project}")
    copies = collect_files(project, harnesses, source)
    handoff_dir = project / "docs" / "handoff"
    if not dry_run:
        handoff_dir.mkdir(parents=True, exist_ok=True)
    known = {path.relative_to(project).as_posix() for path in copies}
    unknown = sorted(set(keep) - known)
    if unknown:
        raise ValueError(f"Unknown template paths for --keep: {', '.join(unknown)}")
    pending = {}
    conflicts = []
    kept = []
    for target, source_path in copies.items():
        name = target.relative_to(project).as_posix()
        if name in keep and target.is_file():
            kept.append(name)
            continue
        parents = target.relative_to(project).parents
        if any((project / parent).is_symlink() or
               ((project / parent).exists() and not (project / parent).is_dir())
               for parent in parents):
            conflicts.append(target)
        elif target.is_symlink() or (target.exists() and (
            not target.is_file() or target.read_bytes() != source_path.read_bytes()
        )):
            conflicts.append(target)
        elif not target.exists():
            pending[target] = source_path

    if conflicts:
        names = "\n".join(f"  {path.relative_to(project)}" for path in conflicts)
        raise ValueError(f"Existing paths need manual reconciliation:\n{names}")

    for name in kept:
        out(f"Kept {name}")
    for target, source_path in pending.items():
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            with source_path.open("rb") as input_file, target.open("xb") as output_file:
                shutil.copyfileobj(input_file, output_file)
            os.chmod(target, source_path.stat().st_mode & 0o777)
        out(target.relative_to(project))
    out(f"{len(pending)} file(s) {'to install' if dry_run else 'installed'}.")
    return [target.relative_to(project).as_posix() for target in pending], kept
