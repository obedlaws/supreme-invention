---
name: sdlc-post-merge-qa
description: Test acceptance criteria against the exact merged revision and record reproducible evidence.
disable-model-invocation: true
argument-hint: "<ticket reference> <merged revision> <environment> [handoff path]"
---

Run shared stage `post-merge-qa`. Read `workflow/README.md` and `workflow/roles/qa.md`. Use QA subagent `qa`. Confirm the exact deployed or checked-out revision. Derive cases from ticket criteria and OpenSpec scenarios, use the configured browser/desktop/API tools, and record results with redacted reproducible evidence. Report unavailable required cases as blocked. Context: $ARGUMENTS
