---
description: Gate implementation on recorded human approval, then use native OpenSpec apply
agent: sdlc-implementer
model: openai/gpt-6-luna#low
---
Run shared workflow stage `apply`. Read `workflow/README.md` and `workflow/roles/implementer.md`. First create/resume the dedicated implementation worktree, then run `python3 workflow/check-plan.py <change-id> <approval.json>` from that worktree against the operator-controlled approval record. A nonzero result blocks all implementation. After a zero exit, load the native `openspec-apply-change` skill with the OpenCode skill tool or invoke the installed OpenSpec release’s native apply command for the same change; preserve task verification updates and the shared handoff contract. Complete tasks with confirmed prerequisites and record blocked tasks in the handoff `blocked_tasks`. Ticket, change ID, approval path and latest handoff: $ARGUMENTS
