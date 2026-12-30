# Codex CLI adapter

This adapter installs trusted-project settings, role definitions and stage prompts under `.codex/`. The shared workflow, role instructions, and handoff schema are
installed separately under `workflow/`. Use fresh sessions for stage boundaries
and keep implementation work (`apply`, `review-fixes`, `corrective-pr`) in dedicated Git worktrees. Other stages run in the primary checkout on `main` without a worktree or branch.

## Account, CLI and model setup

1. Install or update the official Codex CLI using the current [Codex CLI
   guide](https://developers.openai.com/codex/cli/).
2. From a terminal, run `codex` and complete sign-in with the intended ChatGPT
   account. Choose the ChatGPT sign-in path for the ChatGPT Plus allowance;
   do not configure `OPENAI_API_KEY` or another API provider for this workflow.
   Usage is shared with ChatGPT under Plus and depends on current plan limits.
3. Confirm the login and active model in the CLI with `/status` and `/model`.
   The project default is `gpt-6-luna` at low effort for routine roles. The
   planner's custom role config requests `gpt-6.2-sol` at medium effort. The
   Sol-medium ceiling follows the project requirement. The human can still
   choose a different model in a session; check `/status` before starting a
   role if strict budget tracking matters.
4. Models and features depend on account, workspace and rollout. If a selected
   model is unavailable, inspect `/model` and the current
   [model availability page](https://learn.chatgpt.com/docs/models?surface=cli).
   Pick an available economical model within the configured allowance, record
   the substitution, and resume later if the allowance is exhausted. Do not
   switch to separately billed API access without explicit operator
   authorization.

The official model reference lists `gpt-6.2-sol` and `gpt-6-luna`. Verify access under the signed-in account. Trust the intended project in Codex so its settings load, then verify with `/status`.

## Role and stage entry points

The standalone profiles under `.codex/agents/` select the model and effort for each role and point to the matching shared role file. Ask Codex to delegate the requested stage to the named profile. For example, ask it to use the `plan_reviewer` agent for the `validate` stage. In a separate Codex session, copy the stage prompt from `.codex/sdlc-prompts.md` and select the role's model with `/model`. Pass the latest machine-readable handoff into the session.

| Stage | Role | Entry point |
| --- | --- | --- |
| `intake` | BA | Select `ba` or use the `intake` prompt in `.codex/sdlc-prompts.md` |
| `propose` | Planner | Select `planner`; invoke native `$openspec-propose` |
| `validate` | Plan reviewer | Select `plan_reviewer`; run `openspec validate <change-id> --strict` |
| `apply` | Implementer | Select `implementer`; run plan gate, then native `$openspec-apply-change` |
| `pr-review` | Code reviewer | Select `code_reviewer` against current PR head |
| `review-fixes` | Implementer | Select `implementer` for the existing feature PR |
| `post-merge-qa` | QA | Select `qa` for the exact merged revision |
| `corrective-pr` | Implementer | Select `implementer` for the dedicated fix worktree |
| `closeout` | QA | Select `qa` after passing QA and archive disposition |

Initialize the native skills with `openspec init . --profile core --scope project --tools codex` if the shared setup did not already initialize them. Restart Codex and check `/skills` for `openspec-propose` and `openspec-apply-change`. Pass the change ID explicitly. Before apply or resuming edits, run `python3 workflow/check-plan.py <change-id>` from the implementation worktree. A nonzero exit blocks implementation.

## Integrations and credentials

Codex CLI and the Codex IDE extension read MCP server configuration from the
same user config. Project `.codex/config.toml` can also define MCP servers, but
it is loaded only for trusted projects. Keep credentials in the environment,
the service's OAuth flow, or the local credential store. Never commit tokens,
paste them into handoffs, or capture them in QA evidence. Add only the MCP tools
needed for the active role.

Merge the selected entries from `.codex/sdlc-mcp.toml.example` into the trusted project's `.codex/config.toml` or a local Codex profile for the relevant role. Launch the harness with only the intended credential variables injected. The example uses read-only Gitea MCP for repository context, while `gt` handles tracker writes. Create the Docker MCP `sdlc-qa` profile or update its name to match the selected project profile. For PinchTab, start a dedicated `pinchtab bridge` and verify `pinchtab health` before launching Codex.

Check the registered servers with `codex mcp list` and inspect the active session with `/mcp`. Use `codex mcp --help` for stdio, HTTP and OAuth options. [Codex MCP setup](https://developers.openai.com/codex/mcp/)

| Service | Codex setup and role use |
| --- | --- |
| Gitea | Install and authenticate `gt` per its official [CLI documentation](https://docs.gitea.com/cli/); verify the server is compatible (the requirement notes Gitea 28+). Configure the official [Gitea MCP server](https://gitea.com/gitea/gitea-mcp) using its published transport and auth instructions. BA and implementer use tracker operations; reviewer reads PR/review state. |
| Dokploy | Configure the official [Dokploy MCP integration](https://docs.dokploy.com/docs/core/mcp) using its current transport/auth details. Give QA read access to environment status and logs. Preview deployment tools should only be enabled when the operator has authorized that action. |
| Docker | Configure the [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway) and select only the needed local service/container actions. Keep documented Docker or Compose commands available for actions the selected MCP server does not cover. Check startup, logs and cleanup against the selected project setup. |
| Browser QA | Configure [Playwright MCP](https://github.com/microsoft/playwright-mcp) or [PinchTab](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md) per its own setup docs. Use dedicated test accounts and sessions. Confirm the selected browser tool can reach the chosen local or staging environment. |
| Native desktop QA | Select and configure the project's desktop automation tool. |

Do not copy credentials into `.codex/config.toml`. For HTTP MCP, prefer
`bearer_token_env_var` or `env_http_headers` over literal headers. For stdio,
use `env_vars` to allow specific names through from the local environment.

## Verification checklist

Run these checks after installation and whenever settings or integrations
change:

1. In the target project, run `codex` and trust the project if prompted.
2. Run `/status` and `/model`; confirm the active account and model. Start the
   planner role and confirm that the requested Sol-medium setting is available;
   inspect the role session's model if Codex falls back.
3. Inspect MCP connectivity with `codex mcp list` and `/mcp`. Then do a
   read-only, role-appropriate check against each configured service. Verify
   Gitea `gt` compatibility and authentication before any ticket or PR write.
4. Confirm OpenSpec and `openspec validate <change-id> --strict` are available.
   In a disposable test clone, confirm the plan gate rejects a missing or
   stale approval and accepts an approval that matches the committed plan.
5. Confirm the selected browser/desktop QA tool can reach its test environment;
   exercise container startup, logs and cleanup through the selected Docker
   MCP/Compose path before using it in project QA.

Record unavailable account models, service permissions and MCP capabilities as setup blockers. Keep fallbacks within the authorized subscription and credential scope.

## Sources checked

- [Codex CLI guide](https://developers.openai.com/codex/cli/)
- [Codex configuration reference](https://developers.openai.com/codex/config-reference/)
- [Codex MCP setup](https://developers.openai.com/codex/mcp/)
- [Codex with ChatGPT plans](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
- [OpenSpec supported tools](https://github.com/Fission-AI/OpenSpec/blob/main/docs/supported-tools.md)
- [Current Codex model availability](https://learn.chatgpt.com/docs/models?surface=cli)
