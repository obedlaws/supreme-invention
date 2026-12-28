#!/usr/bin/env python3
"""Copy shared workflow files and selected harness templates into a project."""

import argparse
import os
from pathlib import Path
import shutil
import sys


SOURCE = Path(__file__).resolve().parent
HARNESSES = ("claude-code", "opencode", "codex", "pi", "antigravity")


def collect_files(project, harnesses):
    copies = {}
    roots = [(SOURCE / "workflow", project / "workflow")]
    if "claude-code" in harnesses:
        roots.append((SOURCE / "skills", project / ".claude" / "skills"))
    if any(harness != "claude-code" for harness in harnesses):
        roots.append((SOURCE / "skills", project / ".agents" / "skills"))
    for harness in harnesses:
        adapter = SOURCE / "harnesses" / harness
        roots.extend([
            (adapter / "project", project),
            (adapter / "README.md", project / "workflow" / "harnesses" / f"{harness}.md"),
        ])

    for source, destination in roots:
        if not source.exists():
            raise ValueError(f"Missing installation source {source}")
        files = [source] if source.is_file() else sorted(
            path for path in source.rglob("*") if path.is_file()
            and "__pycache__" not in path.parts
        )
        for path in files:
            target = destination if source.is_file() else destination / path.relative_to(source)
            if target in copies and copies[target].read_bytes() != path.read_bytes():
                raise ValueError(f"Conflicting templates for {target.relative_to(project)}")
            copies[target] = path
    return copies


def install(project, harnesses, dry_run, keep=()):
    if not project.is_dir():
        raise ValueError(f"Project directory does not exist: {project}")
    copies = collect_files(project, harnesses)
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
    for target, source in copies.items():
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
            not target.is_file() or target.read_bytes() != source.read_bytes()
        )):
            conflicts.append(target)
        elif not target.exists():
            pending[target] = source

    if conflicts:
        names = "\n".join(f"  {path.relative_to(project)}" for path in conflicts)
        raise ValueError(f"Existing paths need manual reconciliation:\n{names}")

    for name in kept:
        print(f"Kept {name}")
    for target, source in pending.items():
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            with source.open("rb") as input_file, target.open("xb") as output_file:
                shutil.copyfileobj(input_file, output_file)
            os.chmod(target, source.stat().st_mode & 0o777)
        print(target.relative_to(project))
    print(f"{len(pending)} file(s) {'to install' if dry_run else 'installed'}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("harness", choices=(*HARNESSES, "all"), nargs="+")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--keep", metavar="PATH", action="append", default=[],
                        help="Use the existing file at this project-relative template path")
    args = parser.parse_args()
    harnesses = HARNESSES if "all" in args.harness else dict.fromkeys(args.harness)
    try:
        install(args.project.resolve(), harnesses, args.dry_run, set(args.keep))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
