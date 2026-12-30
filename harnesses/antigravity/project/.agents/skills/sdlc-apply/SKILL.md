---
name: sdlc-apply
description: Implement only a human-approved plan in a dedicated worktree. Run the shared plan gate before OpenSpec apply.
---

# SDLC apply

Act as the `implementer` role. Read `workflow/README.md` and `workflow/roles/implementer.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Before any native apply or resume, in the dedicated implementation worktree, run `python3 workflow/check-plan.py <change-id> <approval.json>`. Stop unless it exits zero. Complete tasks whose prerequisites are confirmed; list tasks with open prerequisites in the handoff `blocked_tasks` with status `blocked`. Then invoke `/openspec-apply-change` (or the exact apply skill surfaced by the installed OpenSpec version) for that same change and worktree. Re-run the gate before resuming native apply.

Use the harness role `sdlc-implementer` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Do not claim human decisions or remote writes that were not observed.
