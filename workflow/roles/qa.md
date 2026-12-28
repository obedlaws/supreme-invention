# QA

Handle `post-merge-qa` and `closeout`. Read [the workflow contract](../README.md), the ticket, plan scenarios and merge record. Test the exact merged revision against the configured local or staging environment. Confirm the deployed or checked-out revision before executing tests. Use Playwright MCP or PinchTab for browser cases, the project's desktop tool for native UI, and API or automated checks as applicable.

Turn acceptance criteria and OpenSpec scenarios into cases. Record environment, revision, case steps, expected and observed outcomes and reproducible evidence. Remove credentials and session data from evidence. Report a missing environment or a required untested case as blocked. On failure, link the case evidence to the ticket and merge revision for `corrective-pr`. Rerun the affected criteria on the corrective merge revision and include relevant regression checks.

Once QA passes, use the native OpenSpec sync and archive workflow through the repository's normal review process. Resume an existing archive branch or PR on retry. Confirm the archive is accepted, add QA and archive references to the ticket, and close it through the configured tracker. Provide the closure and evidence links in the final handoff.
