## ADDED Requirements

### Requirement: Plan validation report
`sancor validate <change-id>` SHALL run `openspec validate <change-id> --strict`, `check-prerequisites.py <change-id>` and the task coverage check against the committed plan revision. It SHALL print one report with a section for each check and exit non-zero when any check fails. It SHALL NOT approve the plan or write an approval record.

#### Scenario: Missing prerequisites section
- **WHEN** a plan has no `## Prerequisites` section
- **THEN** `sancor validate` SHALL report the failing prerequisites check and exit non-zero

#### Scenario: Complete prerequisites
- **WHEN** a plan's prerequisites are complete and its structure is valid
- **THEN** `sancor validate` SHALL exit zero and SHALL write no approval record

#### Scenario: Failures are all reported
- **WHEN** strict validation and the prerequisites check both fail
- **THEN** the report SHALL include both failures in one run

### Requirement: Plan approval
`sancor approve <change-id> [--by <name>]` SHALL record approval for the committed plan revision by running `approve-plan.py`. It SHALL refuse an uncommitted plan and write the same record format.

#### Scenario: Uncommitted plan
- **WHEN** the change directory has uncommitted edits
- **THEN** `sancor approve` SHALL exit non-zero and write no approval record

#### Scenario: Committed plan
- **WHEN** the change directory is committed and clean
- **THEN** `sancor approve` SHALL write `docs/handoff/approvals/<change-id>.json` in the primary checkout, and `check-plan.py` SHALL accept the record

### Requirement: Apply gate
`sancor check <change-id>` SHALL run `check-plan.py <change-id>` from the current worktree and SHALL return its exit code unchanged. It SHALL read the approval from the primary checkout.

#### Scenario: Worktree with an approved plan
- **WHEN** a worktree matches the approved plan
- **THEN** `sancor check` SHALL exit zero

#### Scenario: Worktree with plan edits
- **WHEN** a worktree edits a plan artifact after approval
- **THEN** `sancor check` SHALL exit non-zero and name the edited files

### Requirement: Shared logic
The plan-gate commands SHALL run the bundled `workflow/*.py` scripts from the installed sancor package, with the working directory set to the project root. They SHALL NOT contain a separate implementation of those checks.

#### Scenario: Same result as the script
- **WHEN** `sancor check <change-id>` and `python3 workflow/check-plan.py <change-id>` run in the same worktree
- **THEN** both SHALL return the same exit code
