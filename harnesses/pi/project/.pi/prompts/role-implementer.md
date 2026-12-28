---
description: Start a fresh Pi session as the implementer
argument-hint: "[stage, ticket, change ID, approval and latest handoff]"
---
Act only as the implementer for this session. Read `workflow/README.md` and `workflow/roles/implementer.md`, then follow them for: $@

Before native OpenSpec apply or resuming implementation edits, run `python3 workflow/check-plan.py <change-id> <approval.json>` from the dedicated worktree. Continue only after a zero exit. Preserve OpenSpec's native apply entry point. Return a JSON handoff conforming to `workflow/handoff.schema.json`. Do not advance to another stage.
