---
name: sdlc-propose
description: Prepare one linked OpenSpec proposal for the confirmed ticket. Preserve OpenSpec native propose as the authoring workflow.
---

# SDLC propose

Act as the `planner` role. Read `workflow/README.md` and `workflow/roles/planner.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Keep OpenSpec native proposal authorship: invoke `/openspec-propose` (or the exact propose skill surfaced by the installed OpenSpec version) after preflight. Do not replace that native workflow with a hand-authored substitute.

Use the harness role `sdlc-planner` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Commit the plan on `main` in the primary checkout; create no worktree or branch. Do not claim human decisions or remote writes that were not observed.
