"""Characterize install.py before its logic moves into the sancor package.

Run from the repository root:

    python3 -m unittest discover -s tests
"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parent.parent
GOLDEN = Path(__file__).resolve().parent / "golden"


def run_installer(project, *args):
    return subprocess.run(
        [sys.executable, str(REPO / "install.py"), str(project), *args],
        capture_output=True, text=True,
    )


class InstallerCharacterization(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "project"
        self.project.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_dry_run_all_matches_golden_and_writes_nothing(self):
        result = run_installer(self.project, "all", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (GOLDEN / "dry-run-all.txt").read_text())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_install_all_matches_golden_file_list(self):
        result = run_installer(self.project, "all")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (GOLDEN / "install-all.txt").read_text())

    def test_conflict_stops_before_copying(self):
        target = self.project / "workflow" / "approve-plan.py"
        target.parent.mkdir(parents=True)
        target.write_text("local edit\n")
        result = run_installer(self.project, "claude-code")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Existing paths need manual reconciliation:", result.stderr)
        self.assertIn("workflow/approve-plan.py", result.stderr)
        # install.py creates the empty docs/handoff directory before its
        # conflict check; characterize that as current behavior, copy no files.
        self.assertEqual([p for p in self.project.rglob("*") if p.is_file()], [target])

    def test_keep_copies_the_rest(self):
        target = self.project / "workflow" / "approve-plan.py"
        target.parent.mkdir(parents=True)
        target.write_text("local edit\n")
        result = run_installer(self.project, "claude-code", "--keep", "workflow/approve-plan.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Kept workflow/approve-plan.py", result.stdout)
        self.assertEqual(target.read_text(), "local edit\n")
        self.assertTrue((self.project / "workflow" / "check-plan.py").is_file())

    def test_unknown_keep_path_is_rejected(self):
        result = run_installer(self.project, "all", "--keep", "nope.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown template paths for --keep: nope.txt", result.stderr)


if __name__ == "__main__":
    unittest.main()
