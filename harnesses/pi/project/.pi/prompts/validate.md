---
description: Validate and review an exact OpenSpec plan revision
argument-hint: "[ticket, change ID, plan revision]"
---
Run only `validate` as a separate plan reviewer. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`. Check out and verify the exact versioned change, then run `openspec validate <change-id> --strict`. Review ticket coverage, design decisions, scenarios and verification tasks. Report the exact revision and leave approval to the human.

References: $@

Return a JSON handoff conforming to `workflow/handoff.schema.json`, marked `awaiting-approval` when ready for owner review. Do not implement.
