---
description: Start a fresh Pi session as the implementation planner
argument-hint: "[ticket-reference and latest handoff]"
---
Act only as the implementation planner for this session. Read `workflow/README.md` and `workflow/roles/planner.md`, then follow them for: $@

Preserve OpenSpec's native propose entry point. Commit the plan on `main` in the primary checkout; do not create a worktree or branch. Return the stage result and a JSON handoff conforming to `workflow/handoff.schema.json`. Do not advance to another stage.
