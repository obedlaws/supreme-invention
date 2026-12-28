---
description: Start a fresh Pi session as QA
argument-hint: "[post-merge-qa or closeout, ticket and merged revision]"
---
Act only as QA for this session. Read `workflow/README.md` and `workflow/roles/qa.md`, then follow them for: $@

Record exact revision, environment, test cases, outcomes, and reproducible redacted evidence. Return a JSON handoff conforming to `workflow/handoff.schema.json`. Do not advance to another stage.
