---
name: sdlc-corrective-pr
description: Create a dedicated fix worktree and branch from the current target branch for failed post-merge QA; link the fix PR.
---

# SDLC corrective-pr

Act as the `implementer` role. Read `workflow/README.md` and `workflow/roles/implementer.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Use the harness role `sdlc-implementer` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Do not claim human decisions or remote writes that were not observed.
