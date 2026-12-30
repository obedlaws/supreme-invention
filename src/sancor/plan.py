"""The plan gate: validate, approve and check an OpenSpec change."""

import re
import subprocess
import sys

from sancor.project import SancorError, require_tool, run_workflow_script


CHANGE_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REQUIREMENT = re.compile(r"^### Requirement: (.+?)\s*$", re.MULTILINE)
TASK = re.compile(r"^\s*[-*+]\s+\[[ xX]\]\s+(\S+)\s+(.*)$")


def require_change(root, change_id):
    if not CHANGE_ID.fullmatch(change_id):
        raise SancorError("Expected a kebab-case OpenSpec change ID.")
    change = root / "openspec" / "changes" / change_id
    if not change.is_dir():
        raise SancorError(f"OpenSpec change not found: openspec/changes/{change_id}")
    return change


def coverage(change):
    """Map each requirement in the delta specs to the tasks that name it.

    A requirement is covered when its exact title appears in a task line. Returns
    (rows, missing) where rows is [(title, [task ids])].
    """
    titles = []
    for spec in sorted((change / "specs").rglob("spec.md")):
        for title in REQUIREMENT.findall(spec.read_text(encoding="utf-8")):
            if title not in titles:
                titles.append(title)
    tasks_path = change / "tasks.md"
    if not tasks_path.is_file():
        raise SancorError("tasks.md is missing from the change.")
    task_lines = tasks_path.read_text(encoding="utf-8").splitlines()
    rows, missing = [], []
    for title in titles:
        pattern = re.compile(rf"\b{re.escape(title)}\b")
        ids = []
        for line in task_lines:
            match = TASK.match(line)
            if match and pattern.search(line):
                ids.append(match.group(1))
        rows.append((title, ids))
        if not ids:
            missing.append(title)
    if not titles:
        missing.append("(no requirements in the delta specs)")
    return rows, missing


def validate(root, change_id):
    """Run the three checks and return (report_lines, passed)."""
    change = require_change(root, change_id)
    lines, passed = [], True

    require_tool("openspec", "Install OpenSpec, then run `sancor doctor`.")
    strict = subprocess.run(
        ["openspec", "validate", change_id, "--strict"],
        cwd=str(root), capture_output=True, text=True,
    )
    passed &= strict.returncode == 0
    lines.append(section("OpenSpec strict validation", strict.returncode == 0,
                         strict.stdout + strict.stderr))

    prerequisites = run_workflow_script(
        "check-prerequisites.py", [change_id, "--root", str(root)], cwd=root, capture=True,
    )
    passed &= prerequisites.returncode == 0
    lines.append(section("Prerequisites", prerequisites.returncode == 0,
                         prerequisites.stdout + prerequisites.stderr))

    rows, missing = coverage(change)
    passed &= not missing
    body = "\n".join(f"{title}: {', '.join(ids) if ids else 'NOT COVERED'}" for title, ids in rows)
    lines.append(section("Task coverage", not missing, body or "(no requirements)"))
    return lines, passed


def section(title, ok, body):
    status = "PASS" if ok else "FAIL"
    return f"== {title}: {status}\n{body.rstrip()}".rstrip()


def approve(root, change_id, by=None):
    require_change(root, change_id)
    args = [change_id, *(["--by", by] if by else [])]
    return relay(run_workflow_script("approve-plan.py", args, cwd=root, capture=True))


def check(root, change_id):
    require_change(root, change_id)
    return relay(run_workflow_script("check-plan.py", [change_id], cwd=root, capture=True))


def relay(result):
    """Print a workflow script's output and return its exit code."""
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    return result.returncode
