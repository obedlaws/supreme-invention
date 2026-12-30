---
name: sdlc-validate
description: Strictly validate and review a proposed OpenSpec change for human approval.
disable-model-invocation: true
argument-hint: "<ticket reference> <change-id> <plan revision> [handoff path]"
---

Run shared stage `validate`. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`. Use `plan-reviewer` in a session separate from planning. Verify the exact plan revision in the primary checkout or a `git archive` export, without creating a worktree or branch, run `openspec validate <change-id> --strict`, assess ticket coverage, then report evidence and any gaps to the human. Run `python3 workflow/check-prerequisites.py <change-id>`, check every external prerequisite is listed with an owner, supply step and status, and run the non-interactive plan grill from `workflow/roles/plan-reviewer.md` against the plan. Do not create an approval record or imply approval. Context: $ARGUMENTS
