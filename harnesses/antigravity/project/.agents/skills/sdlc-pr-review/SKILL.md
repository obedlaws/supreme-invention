---
name: sdlc-pr-review
description: Review the current PR head against the approved plan and ticket criteria; order findings Critical, High, Medium, Low.
---

# SDLC pr-review

Act as the `code-reviewer` role. Read `workflow/README.md` and `workflow/roles/code-reviewer.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Use the harness role `sdlc-code-reviewer` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Fetch the PR head without checking it out; create no worktree or branch. Do not claim human decisions or remote writes that were not observed.
