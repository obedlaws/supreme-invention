"""Tests for the sancor commands. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from sancor import manifest, plan, update  # noqa: E402
from sancor.cli import main as sancor_main  # noqa: E402
from sancor.install import collect_files  # noqa: E402
from sancor.project import SancorError, project_root  # noqa: E402
from sancor.assets import HARNESSES  # noqa: E402

HAS_OPENSPEC = shutil.which("openspec") is not None
HAS_GIT = shutil.which("git") is not None

HEADER = "| Prerequisite | Type | Needed by | Owner | Supply step | Status |\n| --- | --- | --- | --- | --- | --- |\n"

PROPOSAL_WITH = """# Proposal

## Why

Example.

## Prerequisites

""" + HEADER + """| none | none | none | none | none | confirmed |
"""

PROPOSAL_WITHOUT = "# Proposal\n\n## Why\n\nExample.\n"

SPEC = """## ADDED Requirements

### Requirement: Greeting output
The tool SHALL print a greeting.

#### Scenario: Greeting printed
- **WHEN** the tool runs
- **THEN** it SHALL print a greeting
"""

DESIGN = "# Design\n\nSmall example.\n"

TASKS_COVERED = """## 1. Work

- [ ] 1.1 Print the greeting (requirement: Greeting output)
"""

TASKS_UNCOVERED = """## 1. Work

- [ ] 1.1 Print something unrelated
"""


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def write_change(root, change_id, proposal, tasks):
    change = root / "openspec" / "changes" / change_id
    (change / "specs" / "greeting").mkdir(parents=True)
    (change / "proposal.md").write_text(proposal)
    (change / "design.md").write_text(DESIGN)
    (change / "tasks.md").write_text(tasks)
    (change / "specs" / "greeting" / "spec.md").write_text(SPEC)
    return change


def capture(func, *args):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
        code = func(*args)
    return code, buffer.getvalue()


class GitProject(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "project"
        self.project.mkdir()
        git(self.project, "init", "-q")
        git(self.project, "config", "user.name", "Test Owner")
        git(self.project, "config", "user.email", "owner@example.invalid")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def commit_all(self, message="commit"):
        git(self.project, "add", "-A")
        git(self.project, "commit", "-q", "-m", message)


class RootAndDryRun(GitProject):
    def test_outside_git_names_git_init(self):
        outside = self.tmp / "plain"
        outside.mkdir()
        with self.assertRaises(SancorError) as context:
            project_root(outside)
        self.assertIn("git init", str(context.exception))

    def test_subdirectory_resolves_to_root(self):
        sub = self.project / "a" / "b"
        sub.mkdir(parents=True)
        self.assertEqual(project_root(sub), self.project.resolve())

    def test_init_dry_run_lists_installer_files_and_writes_nothing(self):
        code, output = capture(sancor_main, ["init", str(self.project), "--dry-run"])
        self.assertEqual(code, 0, output)
        expected = sorted(collect_files(self.project.resolve(), list(HARNESSES)))
        for target in expected:
            self.assertIn(target.relative_to(self.project.resolve()).as_posix(), output)
        written = [p for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts]
        self.assertEqual(written, [])


@unittest.skipUnless(HAS_OPENSPEC and HAS_GIT, "needs git and openspec")
class InitAndUpdate(GitProject):
    def test_init_writes_installer_files_and_manifest(self):
        code, output = capture(sancor_main, ["init", str(self.project)])
        self.assertEqual(code, 0, output)
        root = self.project.resolve()
        expected = {p.relative_to(root).as_posix() for p in collect_files(root, list(HARNESSES))}
        record = manifest.load(root)
        self.assertEqual(set(record["files"]), expected)
        self.assertTrue((root / "openspec").is_dir())

    def test_init_conflict_stops_and_keep_copies_rest(self):
        target = self.project / "workflow" / "approve-plan.py"
        target.parent.mkdir(parents=True)
        target.write_text("local edit\n")
        code, output = capture(sancor_main, ["init", str(self.project), "--harness", "codex"])
        self.assertEqual(code, 1)
        self.assertIn("workflow/approve-plan.py", output)
        self.assertFalse((self.project / ".sancor").exists())
        code, output = capture(sancor_main, ["init", str(self.project), "--harness", "codex",
                                             "--keep", "workflow/approve-plan.py"])
        self.assertEqual(code, 0, output)
        self.assertEqual(target.read_text(), "local edit\n")
        self.assertTrue((self.project / "workflow" / "check-plan.py").is_file())

    def test_update_keeps_edited_and_refreshes_unedited(self):
        self.assertEqual(capture(sancor_main, ["init", str(self.project)])[0], 0)
        root = self.project.resolve()
        edited = root / "workflow" / "approve-plan.py"
        edited.write_text("project edit\n")
        # Simulate an older template: the project copy matches what sancor recorded.
        stale = root / "workflow" / "check-plan.py"
        stale.write_text("old template\n")
        record = manifest.load(root)
        record["files"]["workflow/check-plan.py"] = manifest.file_digest(stale)
        import json
        (root / ".sancor" / "manifest.json").write_text(json.dumps(record))
        # Record approve-plan.py with the digest from before the project edit.
        record["files"]["workflow/approve-plan.py"] = "0" * 64
        (root / ".sancor" / "manifest.json").write_text(json.dumps(record))

        plan_ = update.plan_update(root, list(HARNESSES))
        kept = dict(plan_["kept"])
        self.assertIn("workflow/approve-plan.py", kept)
        self.assertIn("workflow/check-plan.py", [name for name, *_ in plan_["update"]])

        code, output = capture(sancor_main, ["update", str(root), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(edited.read_text(), "project edit\n")
        self.assertEqual(stale.read_text(), "old template\n")

        code, output = capture(sancor_main, ["update", str(root), "--yes"])
        self.assertEqual(code, 0, output)
        self.assertEqual(edited.read_text(), "project edit\n")
        self.assertNotEqual(stale.read_text(), "old template\n")

    def test_update_without_confirmation_writes_nothing(self):
        self.assertEqual(capture(sancor_main, ["init", str(self.project)])[0], 0)
        root = self.project.resolve()
        (root / "workflow" / "check-plan.py").write_text("old\n")
        record = manifest.load(root)
        record["files"]["workflow/check-plan.py"] = manifest.file_digest(root / "workflow" / "check-plan.py")
        import json
        (root / ".sancor" / "manifest.json").write_text(json.dumps(record))
        with unittest.mock.patch("builtins.input", side_effect=EOFError):
            code, output = capture(sancor_main, ["update", str(root)])
        self.assertIn("No terminal to confirm on", output)
        self.assertEqual((root / "workflow" / "check-plan.py").read_text(), "old\n")

    def test_update_refuses_project_without_manifest(self):
        code, output = capture(sancor_main, ["update", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("No sancor manifest", output)


@unittest.skipUnless(HAS_OPENSPEC and HAS_GIT, "needs git and openspec")
class PlanGate(GitProject):
    def setUp(self):
        super().setUp()
        self.assertEqual(capture(sancor_main, ["init", str(self.project)])[0], 0)
        git(self.project, "add", "-A")
        git(self.project, "commit", "-q", "-m", "install workflow")

    def test_validate_fails_without_prerequisites_section(self):
        write_change(self.project, "greeting", PROPOSAL_WITHOUT, TASKS_COVERED)
        self.commit_all("plan")
        code, output = capture(sancor_main, ["validate", "greeting", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("== Prerequisites: FAIL", output)
        self.assertIn("== Task coverage: PASS", output)

    def test_validate_passes_complete_plan(self):
        write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        self.commit_all("plan")
        code, output = capture(sancor_main, ["validate", "greeting", str(self.project)])
        self.assertEqual(code, 0, output)
        self.assertIn("Validation passed.", output)

    def test_validate_refuses_uncommitted_plan(self):
        write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        code, output = capture(sancor_main, ["validate", "greeting", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("== Committed revision: FAIL", output)

    def test_validate_reports_the_committed_revision(self):
        change = write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        self.commit_all("plan")
        head = git(self.project, "rev-parse", "HEAD")
        code, output = capture(sancor_main, ["validate", "greeting", str(self.project)])
        self.assertEqual(code, 0, output)
        self.assertIn(f"Revision: {head}", output)
        self.assertEqual((change / "tasks.md").read_text(), TASKS_COVERED)

    def test_validate_reports_uncovered_requirement(self):
        write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_UNCOVERED)
        self.commit_all("plan")
        code, output = capture(sancor_main, ["validate", "greeting", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("Greeting output: NOT COVERED", output)

    def test_approve_refuses_uncommitted_plan(self):
        write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        code, output = capture(sancor_main, ["approve", "greeting", "--by", "Owner", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("Commit the reviewed plan before approving it", output)
        self.assertFalse((self.project / "docs" / "handoff" / "approvals" / "greeting.json").exists())

    def test_approve_then_check_passes_and_edit_blocks(self):
        change = write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        self.commit_all("plan")
        code, output = capture(sancor_main, ["approve", "greeting", "--by", "Owner", str(self.project)])
        self.assertEqual(code, 0, output)
        approval = self.project / "docs" / "handoff" / "approvals" / "greeting.json"
        self.assertTrue(approval.is_file())
        code, output = capture(sancor_main, ["check", "greeting", str(self.project)])
        self.assertEqual(code, 0, output)
        (change / "design.md").write_text("# Design\n\nChanged after approval.\n")
        code, output = capture(sancor_main, ["check", "greeting", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("design.md", output)

    def test_check_matches_script_exit_code(self):
        write_change(self.project, "greeting", PROPOSAL_WITH, TASKS_COVERED)
        self.commit_all("plan")
        script = REPO / "workflow" / "check-plan.py"
        direct = subprocess.run([sys.executable, str(script), "greeting"], cwd=self.project,
                                capture_output=True, text=True).returncode
        code, _ = capture(sancor_main, ["check", "greeting", str(self.project)])
        self.assertEqual(code, direct)


class ToolPath(GitProject):
    """Run commands with a PATH that holds only git and python3."""

    def setUp(self):
        super().setUp()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        for tool in ("git", "python3"):
            found = shutil.which(tool)
            self.assertIsNotNone(found, tool)
            (self.bin / tool).symlink_to(found)
        self.saved_path = os.environ["PATH"]
        os.environ["PATH"] = str(self.bin)

    def tearDown(self):
        os.environ["PATH"] = self.saved_path
        super().tearDown()

    def test_init_stops_before_writing_when_openspec_is_missing(self):
        code, output = capture(sancor_main, ["init", str(self.project)])
        self.assertEqual(code, 1)
        self.assertIn("openspec", output)
        self.assertIn("sancor doctor", output)
        written = [p for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts]
        self.assertEqual(written, [])

    def test_doctor_fails_on_missing_required_tool_only(self):
        code, output = capture(sancor_main, ["doctor"])
        self.assertEqual(code, 1)
        self.assertIn("openspec: NOT FOUND (required)", output)
        self.assertIn("gt: not found (optional)", output)
        self.assertNotIn("claude: NOT FOUND", output)


class Coverage(unittest.TestCase):
    def test_requirement_titles_must_appear_in_tasks(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            change = tmp / "change"
            (change / "specs" / "a").mkdir(parents=True)
            (change / "specs" / "a" / "spec.md").write_text(SPEC)
            (change / "tasks.md").write_text(TASKS_UNCOVERED)
            rows, missing = plan.coverage(change)
            self.assertEqual(rows, [("Greeting output", [])])
            self.assertEqual(missing, ["Greeting output"])
            (change / "tasks.md").write_text(TASKS_COVERED)
            rows, missing = plan.coverage(change)
            self.assertEqual(rows, [("Greeting output", ["1.1"])])
            self.assertEqual(missing, [])
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
