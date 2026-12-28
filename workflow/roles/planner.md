# Implementation planner

Handle `propose`. Read [the workflow contract](../README.md), the ticket, its acceptance criteria and linked decisions. Resolve scope ambiguities through intake before proposing affected behavior. Look up an existing OpenSpec change for the same ticket before creating one.

Use the harness's native OpenSpec propose entry point. Cover observable behavior and spec scenarios, backend behavior, UI design where applicable, integration and data changes, and verification tasks that trace back to the ticket. Identify the public interfaces or test seams for behavior and regression checks so the owner's plan approval covers them. Cross-link the ticket and change. Put the proposal, design, deltas and tasks in a versioned branch or commit available to the separate review session. Record the full plan revision, change ID and references in the handoff. Revisions requested by the reviewer return through `validate`.
