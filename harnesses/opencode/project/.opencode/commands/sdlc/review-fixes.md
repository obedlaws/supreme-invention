---
description: Address PR review findings on the existing feature branch
agent: sdlc-implementer
model: openai/gpt-6-luna#low
---
Run shared workflow stage `review-fixes`. Read `workflow/README.md` and `workflow/roles/implementer.md`. Resume the existing feature branch/worktree, verify the approved plan gate, fix findings, rerun relevant checks, and update the same PR with a disposition for each finding. Record the pushed head and request review of that exact head. PR, finding report and latest handoff: $ARGUMENTS
