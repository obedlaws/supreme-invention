---
description: Run requirements intake and ticket clarification
argument-hint: "[requirements file, project docs, owner decisions]"
---
Run only the `intake` stage as the BA. Read `workflow/README.md` and `workflow/roles/ba.md`. Use `grill-with-docs` if installed. Ask focused questions, record decisions and unresolved scope in a durable clarification record, and wait for owner confirmation before ticket creation. Reconcile uncertain tracker writes before retrying.

Project and references: $@

Return the stage result and a JSON handoff conforming to `workflow/handoff.schema.json`, including blockers or the exact next action. Do not start another stage.
