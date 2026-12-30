# Plan reviewer

Handle `validate` in a separate session from planning. Read [the workflow contract](../README.md), the ticket and the exact versioned change. Do not create a worktree or branch. Use the primary checkout when its `HEAD` is the proposed commit. Otherwise export the commit's tree with `git archive <revision> | tar -x -C <scratch-dir>` and validate there. Verify that the checkout or export matches the proposed commit, with the same contents in the change directory. Run `openspec validate <change-id> --strict` and record the exit status and relevant output.

Check that the proposal covers the ticket, the design resolves relevant decisions, and the deltas, scenarios and tasks can verify the acceptance criteria. Report gaps with locations and proposed changes. A passing report identifies the exact change and full revision for the human to review. Leave the approval decision to the human and record or link it with that revision.
