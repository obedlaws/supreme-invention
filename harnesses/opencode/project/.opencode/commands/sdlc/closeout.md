---
description: Archive a completed OpenSpec change and close the linked ticket after passing QA
agent: sdlc-qa
model: openai/gpt-6-luna#low
---
Run shared workflow stage `closeout`. Read `workflow/README.md` and `workflow/roles/qa.md`. Confirm passing QA for the actual merged revision, then sync/archive the OpenSpec change through the native workflow and normal review process. Preserve durable ticket, PR, QA and archive references; reconcile uncertain tracker outcomes before retrying close. Ticket, change ID, merged revision, QA record and latest handoff: $ARGUMENTS
