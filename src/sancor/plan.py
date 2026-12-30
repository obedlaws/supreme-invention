"""The plan gate: validate, approve and check an OpenSpec change."""

from pathlib import Path
import io
import re
import subprocess
import sys
import tarfile
import tempfile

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


def committed_export(root, change_id, scratch):
    """Export the committed openspec/ tree at HEAD into `scratch` and return its root.

    Validation reads the committed revision, not the working tree, so the result
    matches the plan commit that the human approves.
    """
    revision = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    archive = subprocess.run(["git", "-C", str(root), "archive", revision, "openspec"],
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(scratch, filter="data")
    return Path(scratch), revision


def uncommitted_changes(root, change_id):
    status = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--",
         f"openspec/changes/{change_id}"],
        capture_output=True, text=True, check=True,
    )
    return status.stdout.strip()


def validate(root, change_id):
    """Run the checks on the committed plan revision and return (report_lines, passed)."""
    require_change(root, change_id)
    lines, passed = [], True

    dirty = uncommitted_changes(root, change_id)
    if dirty:
        lines.append(section("Committed revision", False,
                             "Commit the plan before validating it. Uncommitted:\n" + dirty))
        return lines, False
    lines.append(section("Committed revision", True, "No uncommitted plan edits."))

    require_tool("openspec", "Install OpenSpec, then run `sancor doctor`.")
    with tempfile.TemporaryDirectory() as scratch:
        export_root, revision = committed_export(root, change_id, scratch)
        lines[0] = f"{lines[0]}\nRevision: {revision}"
        change = export_root / "openspec" / "changes" / change_id
        if not change.is_dir():
            raise SancorError(f"OpenSpec change not found at the committed revision: {change_id}")

        strict = subprocess.run(
            ["openspec", "validate", change_id, "--strict"],
            cwd=str(export_root), capture_output=True, text=True,
        )
        passed &= strict.returncode == 0
        lines.append(section("OpenSpec strict validation", strict.returncode == 0,
                             strict.stdout + strict.stderr))

        prerequisites = run_workflow_script(
            "check-prerequisites.py", [change_id, "--root", str(export_root)],
            cwd=export_root, capture=True,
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
