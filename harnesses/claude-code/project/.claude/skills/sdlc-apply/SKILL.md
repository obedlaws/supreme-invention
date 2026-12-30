---
name: sdlc-apply
description: Verify the human approval gate and prepare native OpenSpec apply in a dedicated worktree.
disable-model-invocation: true
argument-hint: "<ticket reference> <change-id> <approval.json> [handoff path]"
---

Run shared stage `apply`. Read `workflow/README.md` and `workflow/roles/implementer.md`. Use implementer subagent `implementer`. In the implementation worktree, first run `python3 workflow/check-plan.py <change-id> <approval.json>` with the supplied values. Stop on nonzero. After a passing gate, invoke the native `/openspec-apply-change` for that same change in that same worktree and proceed according to the role. Complete tasks whose prerequisites are confirmed; leave tasks with open prerequisites unchecked and list them in the handoff `blocked_tasks`, setting status `blocked`. Never create or modify the human approval record. Context: $ARGUMENTS
