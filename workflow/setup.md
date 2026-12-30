# Local setup

1. Install Git, Python 3.10 or newer, OpenSpec, the selected harness and `gt` when using Gitea. Install `sancor` with the Linux installer, then run `sancor doctor`; it checks `git --version`, `python3 --version`, `openspec --version`, `gt --version` and the harness CLI versions. Without `sancor`, check each one by hand. Use the installed adapter README for subscription sign-in, model and effort checks and discovery of role entry points. Confirm that each configured model can respond to a short prompt under the intended account and save its resolved ID and effort. Report unavailable models and exhausted allowance as blocked and retain the handoff for resume. A move to separately billed API access requires explicit operator authorization.
2. In the target project, run `sancor init`. It installs the shared workflow and the selected adapters, then runs the OpenSpec setup below for the matching tools. Use `sancor init --dry-run` to preview, and `--keep <path>` for files you merged by hand. Follow the adapter's instructions to verify native command or skill discovery. Without `sancor`, initialize OpenSpec for the installed adapters. This example selects all five. Keep the core workflows for propose, apply, sync and archive enabled.

   ```sh
   openspec init . --profile core --scope project --tools claude,opencode,codex,pi,antigravity-cli
   openspec list
   ```

   This command was verified with OpenSpec 2.4.2. It installs the core OpenSpec skills for local project use. For an older release without the `antigravity-cli` target, use the `agents` target to install native skills in `.agents/skills/` for `agy`.

   In an existing OpenSpec project, use its initialization and update policy when enabling additional integrations. Version the shared workflow and non-secret project adapters on the pilot's target branch so each worktree receives them. Restart the harness after installing commands or skills. [OpenSpec supported tools](https://github.com/Fission-AI/OpenSpec/blob/main/docs/supported-tools.md)

3. Agree on the pilot's tracker repository, remote and target branch, the `docs/handoff/` directory (created by the installer) and approvers, merge blockers and approvers, QA environment and selected tools. Record them in project settings or project documentation and supply the reference at each stage. Confirm any external skill revisions and model choices with the project owner.
4. Verify the tracker and the integrations selected for the pilot as described below. Keep credentials in local credential storage or injected environment variables. Give each role only the credentials and tools it needs. Record the version, confirmed capability and smoke check result, with secrets removed.
5. Start with `intake` and the original requirements file. Provide the preceding handoff when running another stage and record plan approval with `sancor approve <change-id>` (or `python3 workflow/approve-plan.py <change-id>`) after reviewing the validation report from `sancor validate <change-id>`. Use a small pilot ticket and verify cross-harness resume by reading its handoff in a second harness. Verify a stale plan and moved PR head return to review and that a failed QA case resumes through the linked corrective PR. [Stage contract](README.md)

Confirm that the installed project can load `ponytail`, `tdd`, and `grill-with-docs`. See [bundled skills](skills.md) for discovery paths, stage usage, and upstream revisions.

## Worktree setup

Only `apply`, `review-fixes` and `corrective-pr` create worktrees. Planning (`propose`), plan review (`validate`), PR review (`pr-review`) and post-merge QA run in the primary checkout on `main` without a worktree or branch; see [stage isolation](README.md#stage-isolation).

For a new feature branch, fetch the configured remote and use `git worktree add -b <feature-branch> <worktree-path> <remote>/<target-branch>`. The target branch already contains the committed plan from `propose`, so no cherry-pick is needed. Run `sancor check <change-id>` in the worktree (or `python3 workflow/check-plan.py <change-id>`). It reads `docs/handoff/approvals/<change-id>.json` from the primary checkout by default. Parallel tickets each get their own worktree and branch and share that approval location. On retry, use `git worktree list` to locate the existing worktree and reuse its branch. Start review in a separate session with the approved plan revision or the exact PR head fetched without checkout. Perform post-merge QA from the exact merged revision in the primary checkout, or in a clone the operator provides.

## Gitea and `gt`

The initial endpoint is `https://od.ibredencion.org/`. Check its version through `/api/v1/version` and confirm it meets the installed client's requirement. The official client documentation specifies Gitea 28 or later. Sign in with `gt auth login` using the configured host. From a pilot clone, run `gt doctor` and confirm that the repository, account and host are the intended ones. To smoke-test reads, use `gt issue list --limit 1` and `gt pr list --limit 1`. Run authorized writes from a clone of the configured repository or pass an explicit repository. [Gitea CLI](https://docs.gitea.com/cli/)

Use the tracker-specific CLI help to select write flags. For a stable operation key, use `gt issue list --state all --search <key>` and inspect exact matches. For a PR, verify both branch and head repository, base and linked ticket against the saved operation. `gt pr view <number> --json url,head_sha,base,review_decision,merge_commit_sha` returns revision metadata in `gt` versions that support these fields. A read failure or ambiguous lookup blocks a retry. Use the tracker's required check status and protection rules for the human merge decision.

Configure Gitea MCP for read access in sessions that need repository and PR context. Use an appropriately scoped token and read-only mode where supported. Try reading the configured pilot repository and a known PR. Keep issue and PR mutations in the configured tracker path so reconciliation and handoffs use the same remote identifiers. [Gitea MCP](https://pkg.go.dev/gitea.com/gitea/gitea-mcp)

## Dokploy

Configure Dokploy MCP with `DOKPLOY_URL=https://dok.ibredencion.org/` and an injected `DOKPLOY_API_KEY`. Use a key scoped to the selected staging project and restrict the server tool set to the capabilities the role needs. Smoke-test environment status and log retrieval, and confirm the reported deployed revision. Preview deployments require separate authorization for the intended environment. [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp)

## Docker and Compose

Configure Docker MCP Gateway with a named profile that includes the selected server and tools for the pilot test service. Inspect the available tools in the harness. For actions outside server coverage, use the project Compose file from the selected checkout. Run the equivalents of these commands with a disposable project name and test configuration.

```sh
docker compose -p sdlc-pilot -f compose.test.yml up -d
docker compose -p sdlc-pilot -f compose.test.yml ps
docker compose -p sdlc-pilot -f compose.test.yml logs --no-color
docker compose -p sdlc-pilot -f compose.test.yml down
```

Confirm startup, usable logs and cleanup, including that the expected containers have stopped. Capture relevant redacted evidence and note which actions used MCP or Compose. [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway)

## Browser and desktop QA

Choose Playwright MCP or PinchTab MCP, configure a dedicated browser session and test account, then verify navigation and an assertion on the permitted test host. Keep credentials, reusable browser profiles and session state outside evidence. For native UI, document the chosen desktop tool, permissions and smoke test against the pilot application. Record required cases as blocked when their environment or tool is unavailable. [Playwright MCP](https://github.com/microsoft/playwright-mcp) · [PinchTab MCP](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md)
