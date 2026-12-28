---
name: sdlc-review-fixes
description: Address findings on the same feature branch, rerun relevant checks, and record a disposition for every finding.
---

# SDLC review-fixes

Act as the `implementer` role. Read `workflow/README.md` and `workflow/roles/implementer.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Recheck approval and scope before edits. If fixes materially change approved behavior, stop and return through propose, validate, and human approval.

Use the harness role `sdlc-implementer` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Do not claim human decisions or remote writes that were not observed.
