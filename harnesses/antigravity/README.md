# Google Antigravity CLI harness

This adapter targets Google's official `agy` CLI. It installs six project custom agents and nine slash-command skills under `.agents/`. Every role uses the shared contract in `workflow/README.md` and the corresponding file under `workflow/roles/`.

## Prerequisites and installation

- Install the official Antigravity CLI and confirm `agy --version`.
- Install Git, Python 3, OpenSpec CLI, and the configured tracker CLI (`gt` for the initial Gitea setup). Complete the project-wide prerequisites in `workflow/setup.md`.
- Install the shared `workflow/` files and this adapter into the target project using the repository installer, for example `python3 install.py /path/to/project antigravity`.
- Sign in to the Google account selected for Antigravity with `agy login`; verify with `agy login --status`. The files here do not assert that a Google subscription includes Antigravity access.

Antigravity's current project customization root is `.agents/` (plural). The installed paths must include `.agents/agents/sdlc-*.md` and `.agents/skills/sdlc-*/SKILL.md`. The intentionally unique `sdlc-` names avoid collisions with OpenSpec and other harnesses sharing `.agents/`. OpenSpec 2.4.2 supports the `antigravity-cli` target for `agy` and writes native skills under `.agents/skills/`. For older releases without that target, use the vendor-neutral `agents` target.

## Roles and models

Use the `/agents` panel or `agy --agent sdlc-planner` to select a role as the primary agent. Each role definition also permits subagent invocation. For stage work, start a fresh role session, pass the ticket/change/PR reference and latest handoff, and invoke the matching skill. Reviewers must be independent of the implementation context. Antigravity subagents start with isolated conversation context; the stage prompt and durable handoff must supply the needed inputs.

The frontmatter selects Google's `pro` model tier for planning and implementation and `flash` for BA, plan review, code review, and QA. These are tier preferences, not a claim about a particular model ID or account entitlement. During setup:

1. Run `agy models` and inspect the available Gemini models for the signed-in account.
2. In a fresh session for each role, use `/model` to select and verify an available Gemini model. Confirm model names and access for every role, and edit the role's `model` tier if that better matches the available account options.
3. Run `agy usage` (or `/usage`) to inspect quota. If access or allowance is unavailable, preserve the stage as blocked and resumable; do not fall back to separately billed API access without explicit operator authorization.

Subscription and account access can only be verified in the operator's signed-in CLI. Model catalogs, plan entitlements, and quotas are account-specific and may change.

## Stage entry points

Type the stage skill slash command in `agy`. The skill instructs the agent to load the named shared role and emit a handoff matching `workflow/handoff.schema.json`. Only `apply`, `review-fixes` and `corrective-pr` create worktrees; the other stages run in the primary checkout on `main` without a worktree or branch.

| Stage | Skill | Role |
| --- | --- | --- |
| Intake | `/sdlc-intake` | `sdlc-ba` |
| Propose | `/sdlc-propose` | `sdlc-planner` |
| Validate | `/sdlc-validate` | `sdlc-plan-reviewer` |
| Apply | `/sdlc-apply` | `sdlc-implementer` |
| PR review | `/sdlc-pr-review` | `sdlc-code-reviewer` |
| Review fixes | `/sdlc-review-fixes` | `sdlc-implementer` |
| Post-merge QA | `/sdlc-post-merge-qa` | `sdlc-qa` |
| Corrective PR | `/sdlc-corrective-pr` | `sdlc-implementer` |
| Closeout | `/sdlc-closeout` | `sdlc-qa` |

For an Antigravity-only setup, run `openspec init . --profile core --scope project --tools antigravity-cli` to install native OpenSpec skills in `.agents/skills/`. If the shared setup already installed the skills, confirm they appear in `agy` with `/skills`. Use `/openspec-propose` and `/openspec-apply-change`, or the names surfaced by the installed OpenSpec version. `/sdlc-propose` prepares the native proposal workflow.

For apply or resume, the implementer must first create or resume the dedicated feature worktree, then run `python3 workflow/check-plan.py <change-id>` there. A nonzero exit blocks any native apply/resume. After a successful check, invoke the native OpenSpec apply skill in that same worktree. Re-run the gate before resuming apply. Human approval remains tied to the reviewed plan revision; the gate does not grant approval.

## Optional MCP integrations

Antigravity CLI reads workspace MCP settings from `.agents/mcp_config.json` and global settings from `~/.gemini/config/mcp_config.json`. Copy the installed `.agents/mcp_config.json.example` into the workspace config and enable the services for the active role. Inject `GITEA_ACCESS_TOKEN` and `DOKPLOY_API_KEY` into the local launch environment or use an operator-managed credential wrapper. Check the selected connections with `agy mcp list` and `/mcp`. Keep live credentials in local storage or the environment. [Antigravity MCP configuration](https://antigravity.google/docs/mcp/)

- **Gitea:** The sample uses the official `gitea-mcp` binary with `-r` read-only mode and the configured host. Export `GITEA_ACCESS_TOKEN` before launching `agy`; the official server reads that variable. Keep ticket and PR writes on configured `gt`. Confirm `gt doctor` and a read-only MCP lookup. The configured instance's Gitea version and credentials require operator verification.
- **Dokploy:** The sample uses official `@dokploy/mcp` with the documented `core` preset, the configured endpoint, and response redaction. Export `DOKPLOY_API_KEY` before launching `agy`. Verify status and log reads and widen tags only if the selected server does not expose the required operation. Use deployment capabilities only when the operator has authorized the target.
- **Docker:** Configure Docker MCP Gateway with a reviewed `sdlc-qa` profile. Verify the profile and available tools. Use the documented Docker/Compose CLI path for container lifecycle actions not covered by the selected server, and verify startup, logs, and cleanup in a disposable project.
- **Browser QA:** Select the isolated Playwright MCP entry or the PinchTab MCP entry. For PinchTab, start a dedicated `pinchtab bridge` and verify `pinchtab health` first. Use dedicated test sessions and accounts. Record the selected tool and environment in the QA handoff. Select a desktop automation tool per project when native UI testing is required.

Do not grant broad MCP permissions by default. Antigravity asks for unconfigured MCP tools; authorize only the exact tool and operation needed for the role. See shared setup instructions for service scope, test accounts, and evidence handling.

## Verification

On the target project, complete these operator checks before the pilot:

1. Run `agy --version`, `agy login --status`, `agy models`, `agy usage`, `openspec --version`, `openspec validate <sample-change> --strict`, `gt doctor`, and `python3 --version`.
2. Check `/agents` for all six `sdlc-*` agents and `/skills` for all nine stage skills. If files were added while a conversation is open, run `/skills reload` or start a new conversation.
3. Verify an available Gemini model in a harmless prompt for every role; record actual model IDs, tier, subscription access, and quota status in the setup handoff.
4. Confirm native OpenSpec propose/apply skills are discoverable alongside the `sdlc-*` stage skills.
5. Verify the apply skill's prompt requires the plan gate before native apply and resume. In a disposable clone, test the shared checker with an operator-created valid approval fixture; only use a stale/mismatched fixture when one was prepared for that purpose.
6. Run `agy mcp list` and verify each selected server's status and role-required operation with non-production data. Mark unavailable integrations as blocked/unconfigured.
7. Confirm each emitted handoff validates against `workflow/handoff.schema.json`. Dry-run the installer into an empty temporary project and inspect the installed paths.

The account, installed CLI version, configured Gitea instance, credentials, and remote service operations cannot be verified from this repository. Record actual target-machine results; do not report setup instructions as completed smoke tests.

## Official references

- [Antigravity CLI reference](https://antigravity.google/docs/cli/reference/)
- [Antigravity plans](https://antigravity.google/docs/plans/)
- [Antigravity models](https://antigravity.google/docs/models/)
- [Antigravity agent skills](https://antigravity.google/docs/skills/)
- [Antigravity custom subagents](https://antigravity.google/docs/subagents/)
- [Antigravity customization discovery](https://antigravity.google/docs/customization-discovery/)
- [Antigravity MCP](https://antigravity.google/docs/mcp/)
- [OpenSpec CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)
- [OpenSpec supported tools](https://github.com/Fission-AI/OpenSpec/blob/main/docs/supported-tools.md)
- [Gitea MCP](https://gitea.com/gitea/gitea-mcp)
- [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp)
- [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway)
- [Playwright MCP](https://github.com/microsoft/playwright-mcp)
- [PinchTab MCP guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md)
