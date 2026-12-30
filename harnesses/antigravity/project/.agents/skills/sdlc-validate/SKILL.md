---
name: sdlc-validate
description: Run strict OpenSpec validation against the exact plan revision, assess coverage, and report for human approval.
---

# SDLC validate

Act as the `plan-reviewer` role. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Run `openspec validate <change-id> --strict` and `python3 workflow/check-prerequisites.py <change-id>`. Check coverage, design clarity, scenarios, task verifiability, and that every external prerequisite is listed. Run the plan grill from `workflow/roles/plan-reviewer.md` with the human, one question at a time, after the checks. Report the exact plan revision; a human owns approval.

Use the harness role `sdlc-plan-reviewer` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Validate in the primary checkout at the proposed commit or from a `git archive` export; create no worktree or branch. Do not claim human decisions or remote writes that were not observed.
