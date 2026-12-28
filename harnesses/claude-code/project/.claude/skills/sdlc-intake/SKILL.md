---
name: sdlc-intake
description: Run requirements intake and, after owner confirmation, create traceable tickets.
disable-model-invocation: true
argument-hint: "<requirements-file-or-reference> [project context and handoff path]"
---

Run shared stage `intake`. Read `workflow/README.md` and `workflow/roles/ba.md`. Use business analyst subagent `ba` in a separate session when available. Use the requirements source and context supplied here: $ARGUMENTS. Ask focused questions; record unresolved decisions and do not ticket affected scope. Create/reconcile tickets only after owner confirmation, using `gt`. Emit one shared JSON handoff per ticket.
