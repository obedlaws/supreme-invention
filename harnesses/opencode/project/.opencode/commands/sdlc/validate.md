---
description: Strictly validate and review a specific OpenSpec plan revision
agent: sdlc-plan-reviewer
model: openai/gpt-6-luna#low
---
Run shared workflow stage `validate`. Read `workflow/README.md` and `workflow/roles/plan-reviewer.md`. Review the ticket and exact committed plan revision in the primary checkout at that commit or from a `git archive` export, without creating a worktree or branch, run `openspec validate <change-id> --strict` and `python3 workflow/check-prerequisites.py <change-id>`, run the plan grill from `workflow/roles/plan-reviewer.md` with the human, one question at a time, after the checks, and report traceable coverage, design, scenario, task, and validation results for the human reviewer. Do not approve on the human's behalf. Change ID, ticket, revision, and latest handoff: $ARGUMENTS
