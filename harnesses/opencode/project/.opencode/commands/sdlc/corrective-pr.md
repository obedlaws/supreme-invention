---
description: Prepare a linked correction PR from failed post-merge QA
agent: sdlc-implementer
model: openai/gpt-6-luna#low
---
Run shared workflow stage `corrective-pr`. Read `workflow/README.md` and `workflow/roles/implementer.md`. Use QA evidence and the original merged revision; create/resume a dedicated fix worktree and branch from the current target branch. Link the ticket, failure and prior merge. If behavior changes, return to planning/validation/human approval and apply the gate before implementation; otherwise check the existing approved plan. Add regression coverage where applicable, then open/reconcile the fix PR and hand off for review. QA handoff and latest record: $ARGUMENTS
