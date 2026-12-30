---
description: Validate and review an exact OpenSpec plan revision
argument-hint: "[ticket, change ID, plan revision]"
---
Run only `validate` as a separate plan reviewer. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`. Verify the exact committed change in the primary checkout or a `git archive` export, without creating a worktree or branch, then run `openspec validate <change-id> --strict` and `python3 workflow/check-prerequisites.py <change-id>`, and run the plan grill from `workflow/roles/plan-reviewer.md` with the human, one question at a time, after the checks. Review ticket coverage, design decisions, scenarios and verification tasks. Report the exact revision and leave approval to the human.

References: $@

Return a JSON handoff conforming to `workflow/handoff.schema.json`, marked `awaiting-approval` when ready for owner review. Do not implement.
