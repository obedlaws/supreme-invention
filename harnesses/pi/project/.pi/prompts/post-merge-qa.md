---
description: Test the exact merged revision after merge
argument-hint: "[ticket, change ID, merged revision and QA environment]"
---
Run only `post-merge-qa` as QA. Read `workflow/README.md` and `workflow/roles/qa.md`. Verify the checked-out or deployed revision is the recorded merged revision. Translate ticket acceptance criteria and OpenSpec scenarios into cases, use the configured browser, desktop, API or automated tools, and capture repeatable redacted evidence. Mark unavailable environments and untested required cases `blocked`.

References: $@

Return a JSON handoff with `passed`, `failed` or `blocked` status. Link failures to the ticket and merge revision. Do not close the ticket.
