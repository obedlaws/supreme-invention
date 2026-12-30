---
description: Run planning preparation for a confirmed ticket using native OpenSpec propose
agent: sdlc-planner
model: openai/gpt-6.2-sol#medium
---
Run shared workflow stage `propose`. Read `workflow/README.md` and `workflow/roles/planner.md`, inspect the ticket and decisions, then load the native `openspec-propose` skill using the OpenCode skill tool or use the native propose command from the installed OpenSpec release. Keep one linked change per ticket and do not start implementation. Commit the planning artifacts on `main` in the primary checkout, without creating a worktree or branch, and write the required handoff. Ticket/input and latest handoff: $ARGUMENTS
