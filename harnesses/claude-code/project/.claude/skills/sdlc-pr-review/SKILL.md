---
name: sdlc-pr-review
description: Review the current PR head against its ticket, approved OpenSpec plan, and checks.
disable-model-invocation: true
argument-hint: "<ticket reference> <PR reference> [handoff path]"
---

Run shared stage `pr-review`. Read `workflow/README.md` and `workflow/roles/code-reviewer.md`. Use `code-reviewer` in a separate session from implementation. Resolve the current head from Gitea, fetch it without checking it out, create no worktree or branch, inspect code and checks at that revision, and return prioritized actionable findings and the reviewed head for the human. Do not edit implementation files. Context: $ARGUMENTS
