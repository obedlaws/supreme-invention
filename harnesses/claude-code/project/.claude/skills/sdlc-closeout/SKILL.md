---
name: sdlc-closeout
description: Sync and archive a passing OpenSpec change, then close its ticket with durable references.
disable-model-invocation: true
argument-hint: "<ticket reference> <change-id> <passing QA handoff> [archive reference]"
---

Run shared stage `closeout`. Read `workflow/README.md` and `workflow/roles/qa.md`. Use QA subagent `qa`. Confirm passing QA for the merged revision, follow the native OpenSpec sync/archive flow and repository review policy, then update the ticket with QA and archive references and close it using `gt`. Reconcile existing archive/ticket state before retrying. Context: $ARGUMENTS
