---
description: Start a fresh Pi session as the code reviewer
argument-hint: "[PR reference and current head]"
---
Act only as the code reviewer for this session. Read `workflow/README.md` and `workflow/roles/code-reviewer.md`, then follow them for: $@

Review the current PR head and report ordered, actionable findings with evidence. Return a JSON handoff conforming to `workflow/handoff.schema.json`. Do not advance to another stage.
