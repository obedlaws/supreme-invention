# Claude Code adapter

This adapter installs project-local Claude Code instructions, six role subagents, nine explicit stage skills, and an optional MCP example. It uses the shared role files and handoff contract in `workflow/`; see the root setup guide for tracker policy, worktree rules, approval records, and evidence requirements.

## Account and model profile

Sign in to Claude Code with the operator's Claude Pro account (`claude` then `/login`). The configured profile pins **Claude Sonnet 5.5** for planning and implementation, and **Claude Haiku 5.5** for intake, plan review, code review, QA, and closeout. Both use account/subscription access. The profile deliberately excludes all 5.6 model IDs. Claude Code currently documents Sonnet 5.5 and Haiku 5.5 IDs and supports a `model` field on custom subagents; the installed CLI and signed-in account still need an operator preflight.

No account is connected in this repository workspace, so Pro entitlement, per-role access, and remaining allowance have not been verified here. On the target machine, run `claude --version`, sign in, open each role subagent or inspect its model in `/agents`, and send a harmless short prompt. Confirm `/model` or the session status reports `claude-sonnet-5-5` for planner/implementer and `claude-haiku-5-5` for routine roles. If a model is unavailable or allowance is exhausted, preserve a blocked handoff and resume when access returns. Do not substitute a 5.6 ID, a separately billed API credential, or another provider without operator authorization. The setup guide remains authoritative if the signed-in Pro account exposes a narrower eligible set.

The custom agents are `ba`, `planner`, `plan-reviewer`, `implementer`, `code-reviewer`, and `qa`. Start a fresh role session by asking Claude to use the matching agent by name (for example `@plan-reviewer`), then supply the stage input and latest handoff. This keeps planning, validation, implementation, review, and QA contexts separate. Only `apply`, `review-fixes` and `corrective-pr` use a worktree per ticket; the other stages run in the primary checkout on `main`, as described by the shared contract. Agents have `Bash` available for project verification and for writing machine-readable handoffs under `docs/handoff/` (create it with `mkdir -p docs/handoff` if needed). Reviewers must not write implementation files; capture their report there. The human records approval with `python3 workflow/approve-plan.py <change-id>`.

## Stage entry points

Invoke these project skills by slash command in Claude Code. Pass the ticket/change/revision and handoff references described by each command's argument hint.

| Stage | Entry point | Role | Native OpenSpec handoff |
| --- | --- | --- | --- |
| `intake` | `/sdlc-intake` | BA (`@ba`) | — |
| `propose` | `/sdlc-propose` | Planner (`@planner`) | `/openspec-propose` |
| `validate` | `/sdlc-validate` | Plan reviewer (`@plan-reviewer`) | `openspec validate <change-id> --strict` |
| `apply` | `/sdlc-apply` | Implementer (`@implementer`) | `python3 workflow/check-plan.py <change-id>`, then `/openspec-apply-change` |
| `pr-review` | `/sdlc-pr-review` | Code reviewer (`@code-reviewer`) | — |
| `review-fixes` | `/sdlc-review-fixes` | Implementer (`@implementer`) | Recheck shared approval gate before edits |
| `post-merge-qa` | `/sdlc-post-merge-qa` | QA (`@qa`) | — |
| `corrective-pr` | `/sdlc-corrective-pr` | Implementer (`@implementer`) | Return to proposal/review if behavior changes |
| `closeout` | `/sdlc-closeout` | QA (`@qa`) | Native OpenSpec sync/archive through repository review |

`/sdlc-propose` prepares the context for native `/openspec-propose`. `/sdlc-apply` checks the shared approval before invoking `/openspec-apply-change`. In a Claude-only project, run `openspec init . --profile core --scope project --tools claude` and confirm `/openspec-propose` and `/openspec-apply-change` appear. For multiple harnesses, use the command in `workflow/setup.md`. Follow the generated command names for the installed OpenSpec version.

The nine `sdlc-*` skills are user-invoked (`disable-model-invocation: true`) because they can lead to tracker, repository, or environment actions. A skill provides a short adapter to the shared role contract; it does not itself record human approval or grant authorization for external writes or deployments.

## Project files and setup

`project/` mirrors the destination project's root. The installer should copy its contents into the target project, including hidden paths. Do not copy `.mcp.json.example` as a live `.mcp.json` until that integration is selected and its credential variables have been securely configured.

1. Install Claude Code and sign in to the Pro account. Check its version and account with `claude --version`, `claude doctor`, `/status`, and `/usage`.
2. Copy the adapter's project template into the target project. Confirm `CLAUDE.md`, `.claude/settings.json`, all six `.claude/agents/*.md`, and all nine `.claude/skills/*/SKILL.md` files are present.
3. Run the shared OpenSpec initialization command from the target project and verify native propose/apply command discovery. Restart Claude Code if new skills do not appear.
4. Configure MCP servers selected for the project. Keep secrets in shell-injected environment variables or local credential storage; do not edit a real token into the committed example. Run `claude mcp list` and `/mcp` to verify connections.
5. Verify each model and role entry point with a harmless prompt, then record the resolved model IDs and access status in the setup handoff. Do not test by creating tickets, PRs, or deployments.

The settings file uses the normal permission prompt mode and denies reads of `.env` files. It does not broadly pre-approve shell commands. Claude Code may ask for permission when running project commands; review prompts in context.

## Integrations

The optional `.mcp.json.example` uses Claude Code's project MCP schema and can be copied to `.mcp.json` after selecting the services. Claude Code project MCP configuration is workspace-scoped and may prompt for trust/approval before connections start.

- **Gitea:** The example invokes the official `gitea.com/gitea/gitea-mcp` Go module in stdio mode with its read-only option and `GITEA_READONLY=true`. Set `GITEA_ACCESS_TOKEN` in the process environment, using the narrowest token that can read the pilot repository, issues, and PRs. Keep ticket and PR writes on `gt`, which remains the authoritative tracker adapter. Verify MCP by reading the configured repository and a known PR, and verify CLI identity using `gt doctor`.
- **Dokploy:** The example uses the official `@dokploy/mcp` stdio package with the configured endpoint, a minimal tool preset, and response redaction. Inject `DOKPLOY_API_KEY` from local credential storage or the environment. Use a project-scoped key that can read environment status/logs. A deployment is a write: do not grant or use a key for preview deployment until the operator authorizes its target. Smoke test status and logs only.
- **Docker:** The example connects `docker mcp gateway run --profile sdlc-qa`. Create and inspect that named profile first, adding only the chosen test-service tools. Check its server and tool list with Docker's CLI before enabling it in Claude Code. For compose lifecycle operations outside selected MCP coverage, follow the `docker compose` commands in `workflow/setup.md`; verify startup, logs, and cleanup in a disposable project.
- **Browser QA:** Select the Playwright MCP or PinchTab entry from the example. Use a dedicated test account and restrict tests to authorized hosts. For PinchTab, run `pinchtab bridge` on localhost and verify readiness with `pinchtab health`. Keep the domain allowlist scoped to the pilot. [PinchTab MCP agent guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md)
- **Desktop QA:** No desktop automation server is enabled by default. Choose the project-appropriate tool in `workflow/setup.md` and document a smoke-tested, least-privilege adapter before using it for native UI cases.

The installer puts Ponytail, TDD, and Grill With Docs under `.claude/skills/`. See `workflow/skills.md` for usage and pinned revisions. Use the project's selected Caveman version for concise routine communication while preserving complete stage artifacts. Graphify remains optional once the project agrees on its trigger and setup.

## Verification checklist

After installing into a real target project:

- Run `claude doctor`, `claude mcp list`, and `/status`; confirm project instructions and selected MCP connections load.
- Inspect `/agents` and `/skills` (or invoke each command) to confirm six role agents and nine `sdlc-*` skills are discovered.
- Confirm the project has native `/openspec-propose` and `/openspec-apply-change`, and `/sdlc-apply` names the plan checker as a required first action.
- Run `openspec validate <sample-change> --strict` against a disposable/sample change without external writes.
- Run `python3 workflow/check-plan.py <sample-change>` with an operator-created test approval fixture in a disposable clone; verify stale or altered plan content fails closed. Never use a live approval file as a test fixture.
- Confirm a read-only Gitea MCP query and `gt` identity; Dokploy status/log reads; Docker profile discovery; and one browser assertion against a permitted test host. Record any skipped service as unconfigured, not passed.
- Review the handoff against `workflow/handoff.schema.json`, confirming it includes project/ticket, stage/status, change, artifact references, branch/revision, PR and next action/blocker as applicable.

The MCP package install commands are not run by this adapter and no service credentials or account entitlement were available for live smoke tests during authoring. Treat the checklist as local setup work and record actual results before a pilot.

## Official documentation checked

- [Claude Code overview](https://code.claude.com/docs/en/overview)
- [Claude Code settings and precedence](https://code.claude.com/docs/en/settings)
- [Claude Code extensions](https://code.claude.com/docs/en/features-overview)
- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)
- [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp)
- [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway)
- [Docker MCP Toolkit client setup](https://docs.docker.com/ai/mcp-catalog-and-toolkit/get-started/)
- [Gitea MCP module](https://pkg.go.dev/gitea.com/gitea/gitea-mcp)
- [Playwright MCP](https://github.com/microsoft/playwright-mcp)
- [PinchTab MCP guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md)
