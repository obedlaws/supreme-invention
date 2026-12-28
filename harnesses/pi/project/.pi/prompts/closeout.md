---
description: Archive the approved OpenSpec change and close the ticket
argument-hint: "[ticket, change ID, passing QA handoff and archive disposition]"
---
Run only `closeout` as QA. Read `workflow/README.md` and `workflow/roles/qa.md`. Confirm passing QA applies to the exact merged revision and required criteria. Use native OpenSpec sync and archive through the repository's normal review process. Resume an existing archive branch or PR on retry. Add QA and accepted archive references to the ticket, then close it through the configured tracker.

References: $@

Return the final JSON handoff with closure and evidence links.
