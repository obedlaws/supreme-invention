---
description: Create a corrective PR for a failed post-merge QA case
argument-hint: "[ticket, failed QA evidence, original merge revision, change and approval]"
---
Run only `corrective-pr` as the implementer. Read `workflow/README.md` and `workflow/roles/implementer.md`. Create or resume a dedicated fix worktree and branch from the current target branch. Link the correction to the ticket, QA evidence and earlier merge. If approved behavior changes, return through `validate` and require a renewed human approval. For fixes within approved behavior, pass `python3 workflow/check-plan.py <change-id> <approval.json>` before edits. Add regression coverage when applicable, push the fix branch and create or reconcile a linked fix PR.

References: $@

Return a JSON handoff for PR review. Do not merge.
