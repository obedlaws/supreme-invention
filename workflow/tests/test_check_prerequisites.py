"""Tests for workflow/check-prerequisites.py. Run from the repository root with:

    python3 -m unittest discover -s workflow/tests -t workflow/tests
"""

import importlib.util
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parent.parent / "check-prerequisites.py"
spec = importlib.util.spec_from_file_location("check_prerequisites", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

HEADER = "| Prerequisite | Type | Needed by | Owner | Supply step | Status |\n| --- | --- | --- | --- | --- | --- |\n"

COMPLETE_PROPOSAL = """# Proposal

## Why

Example.

## Prerequisites

""" + HEADER + """| Operator-supplied isolated runner | environment | 1.2, 3.1 | Operator | Provision a runner and share its label | open |
| Claude Code sign-in | access | 2.1 | Operator | Run the harness login on the runner | confirmed |
"""

NONE_PROPOSAL = """# Proposal

## Prerequisites

""" + HEADER + "| none | - | - | - | - | confirmed |\n"

WAFFLR_TASKS = """## 1. Harness

- [ ] 1.1 Write the adapter
- [ ] 1.2 Run the prompt on the isolated runner with sign-in
- [ ] 2.1 Confirm the OpenCode account and permissions
"""


class CheckPrerequisitesTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.plan = Path(self._tmp.name) / "plan"
        self.plan.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        (self.plan / name).write_text(text, encoding="utf-8")

    def test_complete_table_passes(self):
        self.write("proposal.md", COMPLETE_PROPOSAL)
        self.write("tasks.md", WAFFLR_TASKS)
        self.assertEqual(checker.check(self.plan), [])

    def test_wafflr_style_plan_with_none_fails(self):
        self.write("proposal.md", NONE_PROPOSAL)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertEqual(len(errors), 1)
        self.assertIn("mentions external dependencies", errors[0])
        self.assertIn("runner", errors[0])

    def test_none_passes_when_tasks_are_internal(self):
        self.write("proposal.md", NONE_PROPOSAL)
        self.write("tasks.md", "## 1. Code\n\n- [ ] 1.1 Add a helper\n")
        self.assertEqual(checker.check(self.plan), [])

    def test_missing_section_fails(self):
        self.write("proposal.md", "# Proposal\n\n## Why\n\nNo table.\n")
        self.write("tasks.md", WAFFLR_TASKS)
        self.assertEqual(checker.check(self.plan),
                         ["proposal.md has no `## Prerequisites` section."])

    def test_missing_owner_fails(self):
        proposal = COMPLETE_PROPOSAL.replace(
            "| Operator | Provision a runner", "|  | Provision a runner")
        self.write("proposal.md", proposal)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertTrue(any("`Owner` is empty" in error for error in errors), errors)

    def test_missing_supply_step_fails(self):
        proposal = COMPLETE_PROPOSAL.replace(
            "| Run the harness login on the runner", "|")
        self.write("proposal.md", proposal)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertTrue(any("`Supply step` is empty" in error for error in errors), errors)

    def test_unknown_status_fails(self):
        proposal = COMPLETE_PROPOSAL.replace("| open |", "| maybe |")
        self.write("proposal.md", proposal)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertTrue(any("Status must be" in error for error in errors), errors)

    def test_wrong_columns_fail(self):
        proposal = COMPLETE_PROPOSAL.replace("| Prerequisite | Type |", "| Thing | Type |", 1)
        self.write("proposal.md", proposal)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertEqual(len(errors), 1)
        self.assertIn("must have the columns", errors[0])

    def test_empty_table_fails(self):
        self.write("proposal.md", "## Prerequisites\n\n" + HEADER)
        self.write("tasks.md", WAFFLR_TASKS)
        errors = checker.check(self.plan)
        self.assertEqual(len(errors), 1)
        self.assertIn("no rows", errors[0])


if __name__ == "__main__":
    unittest.main()
