---
name: sdlc-review-fixes
description: Address review findings on the existing feature branch and update the same PR.
disable-model-invocation: true
argument-hint: "<ticket reference> <PR reference> <findings> <approval.json> [handoff path]"
---

Run shared stage `review-fixes`. Read `workflow/README.md` and `workflow/roles/implementer.md`. Use implementer subagent `implementer`, resume the existing feature worktree, and run the approval gate before edits. Resolve findings on the same branch, rerun relevant checks, update dispositions and the PR head, then request a fresh review. Context: $ARGUMENTS
