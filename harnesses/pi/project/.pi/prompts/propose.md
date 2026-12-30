---
description: Run OpenSpec planning for a confirmed ticket
argument-hint: "[ticket reference, decisions, latest handoff]"
---
Run only `propose` as the planner. Read `workflow/README.md` and `workflow/roles/planner.md`. Check for an existing change linked to this ticket before creating one. Use OpenSpec's native `/skill:openspec-propose` entry point to create the proposal, design, spec deltas and tasks. Link the ticket and change, then commit the plan on `main` in the primary checkout, without a worktree or branch, so the separate reviewer can access it.

Ticket and context: $@

Return the full plan revision and a JSON handoff conforming to `workflow/handoff.schema.json`. Do not implement.
