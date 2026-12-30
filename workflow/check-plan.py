#!/usr/bin/env python3
"""Require a human-approved OpenSpec plan before the SDLC apply entry point."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


def git(root, *args):
    result = subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return result.stdout


def plan_at(root, revision, plan_dir):
    entries = git(root, "ls-tree", "-r", "-z", revision, "--", str(plan_dir))
    artifacts = {}
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.split(b"\t", 1)
        mode, kind, blob = metadata.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("Approved plan contains a non-regular file.")
        artifacts[Path(name.decode()).relative_to(plan_dir)] = git(
            root, "cat-file", "blob", blob.decode()
        )
    return artifacts


def plan_on_disk(root, plan_dir):
    current = root / plan_dir
    if any((root / path).is_symlink() for path in (plan_dir, *plan_dir.parents)):
        raise ValueError("OpenSpec change path contains a symlink.")
    artifacts = {}
    for path in current.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"OpenSpec change contains a symlink: {path.relative_to(root)}")
        if path.is_file():
            artifacts[path.relative_to(current)] = path.read_bytes()
        elif not path.is_dir():
            raise ValueError(f"OpenSpec change contains a non-regular file: {path.relative_to(root)}")
    return artifacts


def normalize_tasks(artifacts):
    tasks = Path("tasks.md")
    artifacts[tasks] = re.sub(
        rb"(?m)^([ \t]*(?:[-*+]|[0-9]+[.)])[ \t]+)\[[ xX]\](?=[ \t])",
        rb"\1[ ]", artifacts[tasks],
    )


def check_plan(change_id, approval_path):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", change_id):
        raise ValueError("Expected a kebab-case OpenSpec change ID.")
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    if not isinstance(approval, dict) or (
        approval.get("decision") != "approved"
        or approval.get("change_id") != change_id
        or not isinstance(approval.get("approved_by"), str)
        or not approval["approved_by"].strip()
    ):
        raise ValueError("A human approval record for this change is required.")

    revision = approval.get("plan_revision")
    if not isinstance(revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision):
        raise ValueError("Approval must identify the full reviewed Git commit.")
    root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().rstrip("\n"))
    if git(root, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip() != revision:
        raise ValueError("The approval must reference a commit, not a tag.")
    plan_dir = Path("openspec") / "changes" / change_id
    approved = plan_at(root, revision, plan_dir)
    current = plan_on_disk(root, plan_dir)
    required = {Path("proposal.md"), Path("design.md"), Path("tasks.md")}
    if not required <= approved.keys() or not any(
        path.parts[0] == "specs" and path.name == "spec.md" for path in approved
    ):
        raise ValueError("The reviewed commit does not contain the required plan artifacts.")
    if approved.keys() != current.keys():
        raise ValueError("The worktree has added or missing plan artifacts. Return to plan review.")

    normalize_tasks(approved)
    normalize_tasks(current)
    differences = sorted(str(path) for path in approved if approved[path] != current[path])
    if differences:
        raise ValueError(f"Plan edits require review: {', '.join(differences)}")


def primary_checkout(root):
    # The first entry of `git worktree list` is the primary checkout, which holds
    # the approval records written by approve-plan.py. Implementation worktrees
    # do not contain them, so the default approval path must resolve there.
    output = git(root, "worktree", "list", "--porcelain").decode()
    first = output.split("\n", 1)[0]
    if not first.startswith("worktree "):
        raise ValueError("Git did not report the primary checkout.")
    return Path(first[len("worktree "):])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("change_id")
    parser.add_argument("approval", type=Path, nargs="?", help="Defaults to docs/handoff/approvals/<change-id>.json in the primary checkout")
    args = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().rstrip("\n"))
        approval = args.approval or primary_checkout(root) / "docs" / "handoff" / "approvals" / f"{args.change_id}.json"
        check_plan(args.change_id, approval)
    except subprocess.CalledProcessError:
        print("Blocked: Git could not resolve the workspace or the approved commit.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Blocked: {error}", file=sys.stderr)
        return 1
    print(f"Approved plan matches worktree for {args.change_id}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
