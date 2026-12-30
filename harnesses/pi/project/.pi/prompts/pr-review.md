---
description: Review the current PR head against its approved plan
argument-hint: "[ticket, PR reference, approved change and plan revision]"
---
Run only `pr-review` in a separate reviewer session. Read `workflow/README.md` and `workflow/roles/code-reviewer.md`. Resolve the current PR head and fetch it without checkout or creating a worktree or branch, then review it against the approved plan, ticket, acceptance criteria and project constraints. Order findings Critical, High, Medium, Low. Include stable IDs, location, impact, fix or verification, and a remediation plan. Report required checks and the exact reviewed head for the human merge decision.

References: $@

Return a JSON handoff. If the head changes, review again before merge.
