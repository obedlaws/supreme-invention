---
description: Test the exact merged revision against ticket and OpenSpec acceptance criteria
agent: sdlc-qa
model: openai/gpt-6-luna#low
---
Run shared workflow stage `post-merge-qa`. Read `workflow/README.md` and `workflow/roles/qa.md`. Test the exact merged revision in the configured local/staging environment. Use configured browser, desktop, API, and automated test integrations as applicable. Record repeatable evidence and a pass, failure, or blocked result; untested required cases or unavailable environments are blocked. Ticket, merge revision, environment and latest handoff: $ARGUMENTS
