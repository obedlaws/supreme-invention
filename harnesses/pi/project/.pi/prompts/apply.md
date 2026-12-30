---
description: Apply a human-approved OpenSpec change in its dedicated worktree
argument-hint: "[ticket, change ID, approval.json path, worktree and latest handoff]"
---
Run only `apply` as the implementer. Read `workflow/README.md` and `workflow/roles/implementer.md`. Use or resume a dedicated feature worktree created from the configured target branch and containing the approved, committed plan. In that worktree run `python3 workflow/check-plan.py <change-id> <approval.json>` before native apply. Continue only if it exits zero. Then use OpenSpec's native `/skill:openspec-apply-change` entry point for that same change. Update task checkboxes only as verification passes; leave tasks with open prerequisites unchecked and list them in the handoff `blocked_tasks`; push the feature branch and create or reconcile its PR.

References: $@

Return the stage result and JSON handoff. A missing/stale approval or failed gate blocks edits and returns to validation. Do not merge.
