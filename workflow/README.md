# Shared SDLC workflow

Run one stage in a fresh role session. Provide the project root, project settings, requested stage, and the latest handoff when resuming. For a new intake, provide the original requirements file and assign a stable intake reference. Later stages use the ticket reference. Load the indicated role and follow the installed harness entry point. Use the repository's own commands and instructions for project work. Every role reads this contract before acting.

| Stage | Role | Required input | Successful output |
| --- | --- | --- | --- |
| `intake` | [BA](roles/ba.md) | Original requirements, project docs, owner decisions | Clarification record and confirmed ticket references |
| `propose` | [Planner](roles/planner.md) | Ticket and clarified decisions | Linked OpenSpec change and committed plan revision |
| `validate` | [Plan reviewer](roles/plan-reviewer.md) | Ticket and exact plan revision | Strict validation, coverage report and interactive plan grill with the human; no approval or doc writes |
| `apply` | [Implementer](roles/implementer.md) | Human plan approval and reviewed revision | Verified feature PR and pushed head |
| `pr-review` | [Code reviewer](roles/code-reviewer.md) | PR and current head | Findings, disposition and reviewed head for human merge |
| `review-fixes` | [Implementer](roles/implementer.md) | Findings and existing PR | Updated head, checks and finding dispositions |
| `post-merge-qa` | [QA](roles/qa.md) | Exact merged revision and configured environment | Tests and evidence, with a pass, failure, or blocked result |
| `corrective-pr` | [Implementer](roles/implementer.md) | Failed QA at the merged revision | Linked correction PR ready for review |
| `closeout` | [QA](roles/qa.md) | Passing QA and approved archive disposition | Reviewed archive, durable references and closed ticket |

## Stage isolation

Only implementation stages create git worktrees and branches: `apply`, `review-fixes` and `corrective-pr`. Each uses its own feature or fix branch and worktree, so tickets can be implemented in parallel without touching the primary checkout or each other's worktrees.

All other stages run in the primary checkout on `main`, and create no worktree and no branch of their own:

- `intake`, `propose`, `validate`, `pr-review`, `post-merge-qa` and `closeout` do not run `git worktree add` and do not create or switch branches.
- `propose` commits the OpenSpec change and plan revision directly on `main`. The commit is the plan revision that `validate`, `approve-plan.py` and `apply` reference.
- `validate` runs at the recorded plan commit. Use the primary checkout when its `HEAD` is that commit. Otherwise export the commit's tree to a scratch directory with `git archive`. Do not check out a different revision in the primary checkout.
- `pr-review` reads the PR head through the tracker and fetches it without switching branches, for example `git fetch <remote> <head-ref>` and then `git diff` against the fetched revision.
- `post-merge-qa` tests the exact merged revision in the primary checkout, or in a clone the operator provides. It does not create a worktree.

## Handoffs and retries

Use [handoff.schema.json](handoff.schema.json) for JSON handoffs. Store one record per stage attempt under `docs/handoff/` in the project. The installer creates this directory; scripts and stage prompts should also create it when running in an uninstalled project. Provide the handoff path to the next session. Use a stable intake reference until the tracker assigns a ticket, then link subsequent records to the tracker ticket. Use Git revision plus repository-relative path, or a durable URL, for evidence the next session must read. JSON paths alone are interpreted relative to the project root. Stages should write through a temporary file beside the destination and rename it into place.

For `blocked`, state the missing prerequisite and next action. When apply completes some tasks and blocks others, use status `blocked`, list each blocked task in `blocked_tasks` with its prerequisite and unblock step, and set `blocker` to a summary. For `awaiting-approval`, identify the exact item and revision awaiting a human decision. For `failed`, provide evidence and the retry or corrective stage. If a stage emitted multiple tickets, write a handoff for each so they can advance independently.

A plan reviewer waiting for approval can emit a handoff like this:

```json
{
  "schema_version": 1,
  "project": "gitea:team/project",
  "ticket": "https://tracker.example/team/project/issues/12",
  "change_id": "example-change",
  "stage": "validate",
  "status": "awaiting-approval",
  "artifacts": {"validation": "https://tracker.example/path/to/validation-report"},
  "branch": "main",
  "revision": "0123456789abcdef0123456789abcdef01234567",
  "pr": null,
  "next_action": "Ask the project owner to approve the reviewed plan revision."
}
```

Reserve and persist a stable operation key before the first tracker write. Record the ticket or PR identifier and URL as soon as the service returns them. Reconcile a timed-out or interrupted creation against the tracker, using the stable key in the ticket body or the ticket and source/target branches in a PR. An ambiguous match leaves the stage blocked for operator reconciliation. Serialize attempts for the same ticket and stage. Concurrent `apply`, `review-fixes` and `corrective-pr` runs for different tickets use separate branches and worktrees; planning and review stages do not (see [stage isolation](#stage-isolation)).

## Approval gates

Plan review runs strict validation, checks the `## Prerequisites` section with [check-prerequisites.py](check-prerequisites.py), and checks coverage at the recorded plan commit, following the rules in [stage isolation](#stage-isolation). Open prerequisites may be approved; apply then leaves the dependent tasks blocked. After reviewing the report, the human records approval from the primary checkout with `python3 workflow/approve-plan.py <change-id>` (optionally `--by <name>`). This captures the current commit and writes `docs/handoff/approvals/<change-id>.json` in the primary checkout. Commit the reviewed plan first; approval is tied to that exact commit. The command uses Git's configured user name by default.

```json
{
  "decision": "approved",
  "change_id": "example-change",
  "plan_revision": "0123456789abcdef0123456789abcdef01234567",
  "approved_by": "project-owner"
}
```

The apply adapter requires this record on every run. From the implementation worktree, run `python3 workflow/check-plan.py <change-id>`. Without a path argument it reads the approval record from the primary checkout's `docs/handoff/approvals/`, so parallel worktrees share one record. An explicit approval path remains supported. A zero exit allows native OpenSpec apply in that worktree. The gate checks committed plan contents against the working tree and permits task checkbox changes. It uses exact artifact content, so other edits require renewed review. Pass the exact same change ID and worktree to the native apply entry point. Handle ticket acceptance criteria changes through a revised plan and a fresh human approval even if the existing files still pass the local check.

The human merge decision refers to the current PR head. Check the remote head, review revision, required checks and finding dispositions at merge time. Use tracker branch protection and a conditional merge against the expected head where available. A moved head returns to PR review. Record the actual merged revision from the tracker for QA.

## Tracker contract

The configured tracker provides issue search/read/create/update/close and PR lookup/read/create/update, with target branch, current head, review and check status, and merged revision. The initial adapter is the operator's configured Gitea instance through `gt`. A replacement resolves the same project and operation keys and supplies the same fields. Role instructions and handoffs stay portable across tracker adapters.

See [local setup and integrations](setup.md). Installed harness instructions are under `workflow/harnesses/`.
