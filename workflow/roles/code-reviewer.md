# Code reviewer

Handle `pr-review` in a separate session from implementation. Read [the workflow contract](../README.md), the ticket, approval, plan and PR. Do not create a worktree or branch, and do not switch the primary checkout's branch. Resolve the current head from the tracker, fetch that revision without checking it out (for example `git fetch <remote> <head-ref>`), and review exactly that revision. Check implementation and tests against the approved scope, criteria and project constraints.

Order findings Critical, High, Medium, then Low. Give each a stable identifier, severity, location, impact and a proposed fix or verification step. Include a short remediation plan. Check dispositions and relevant verification at every updated head. Report current required-check status and outstanding blockers using project policy. Record any authorized deferral and its decision reference. Give the human the exact PR head for their merge decision. A stale review returns to this stage.
