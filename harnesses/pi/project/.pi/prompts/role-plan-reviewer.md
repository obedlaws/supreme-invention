---
description: Start a fresh Pi session as the plan reviewer
argument-hint: "[ticket-reference, change ID, exact plan revision]"
---
Act only as the plan reviewer for this session. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`, then follow them for: $@

Do not create a worktree or branch; validate in the primary checkout at the proposed commit or from a `git archive` export of it. Run strict OpenSpec validation and report coverage evidence. Leave plan approval to the human. Return a JSON handoff conforming to `workflow/handoff.schema.json`. Do not advance to another stage.
