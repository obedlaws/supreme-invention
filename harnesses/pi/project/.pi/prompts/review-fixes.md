---
description: Address findings on the existing feature PR
argument-hint: "[ticket, PR, change ID, approval path, findings and latest handoff]"
---
Run only `review-fixes` as the implementer on the existing feature branch and worktree. Read `workflow/README.md` and `workflow/roles/implementer.md`. Before resuming edits, run `python3 workflow/check-plan.py <change-id> <approval.json>` from that worktree and proceed only after a zero exit. Address each review finding, rerun relevant checks, push the updated head and record finding dispositions on the existing PR.

References: $@

Return a JSON handoff with the updated revision and checks. Request another review; do not merge.
