---
name: sdlc-corrective-pr
description: Prepare a corrective PR for a failed post-merge QA case.
disable-model-invocation: true
argument-hint: "<ticket reference> <failed QA handoff> <merge revision> [change-id and approval]"
---

Run shared stage `corrective-pr`. Read `workflow/README.md` and `workflow/roles/implementer.md`. Use implementer subagent `implementer`. Create/resume a dedicated fix worktree from the current target branch, link the failed QA evidence and original merge, add regression coverage where applicable, and check the approval gate before editing. If approved behavior changes, return through propose/validate and require human approval before implementation. Context: $ARGUMENTS
