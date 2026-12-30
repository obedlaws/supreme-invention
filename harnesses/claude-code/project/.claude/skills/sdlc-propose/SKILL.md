---
name: sdlc-propose
description: Prepare the planner stage and launch the native OpenSpec propose workflow.
disable-model-invocation: true
argument-hint: "<ticket reference> [clarification record and handoff path]"
---

Run shared stage `propose`. Read `workflow/README.md` and `workflow/roles/planner.md`. Use planner subagent `planner` in a separate session when available. Check the ticket and prior handoff for an existing change before creating one. Then invoke OpenSpec's native `/openspec-propose` for this ticket. Ensure ticket/change cross-links, review artifacts committed on `main` in the primary checkout (no worktree or branch), a `## Prerequisites` section listing every external dependency, and a shared handoff with the exact change revision. Context: $ARGUMENTS
