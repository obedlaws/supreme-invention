---
name: sdlc-closeout
description: After QA passes, coordinate reviewed OpenSpec sync/archive and record durable QA/archive references before ticket closure.
---

# SDLC closeout

Act as the `qa` role. Read `workflow/README.md` and `workflow/roles/qa.md`. Input must include the project, ticket or intake reference, relevant change/PR/revision, and latest handoff.


Use the harness role `sdlc-qa` in a fresh role session (or select it as the primary agent). Complete only this stage. Preserve durable artifacts and emit a handoff conforming to `workflow/handoff.schema.json`, including status, artifact references, branch/revision, PR, and next action/blocker as applicable. Do not claim human decisions or remote writes that were not observed.
