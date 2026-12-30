# Pi harness

This adapter provides Pi project prompt templates for all six workflow roles and all nine stages. The project files live in `project/`; the repository installer copies their contents into the target project root. This README is intended to be copied to `workflow/harnesses/pi.md`.

## Requirements and setup

Install Git, Python 3.10+, OpenSpec, Pi, and `gt` for the Gitea tracker. Follow `workflow/setup.md` for the shared tracker, worktree, approval, QA, and service setup. Check `git --version`, `python3 --version`, `openspec --version`, `pi --version`, and `gt --version` (when using Gitea). Pi uses project resources only after the project is trusted; inspect `.pi/` before accepting its trust prompt.

Initialize OpenSpec for Pi in the target project, following that project's existing initialization policy:

```sh
openspec init . --profile core --scope project --tools pi
openspec list
```

OpenSpec 2.4.2 writes native skills under `.agents/skills/`. Use Pi’s explicit skill commands `/skill:openspec-propose` and `/skill:openspec-apply-change`. For an existing project using an earlier OpenSpec release, use the native commands its setup generated. [Pi skills](https://docs.pi.dev/latest/skills)

After copying this adapter and installing OpenSpec resources, start Pi from the project root and run `/reload` if the session was already open. Check `/` completion for `/intake`, `/propose`, `/validate`, `/apply`, `/pr-review`, `/review-fixes`, `/post-merge-qa`, `/corrective-pr`, and `/closeout`. Role-only entry points are `/role-ba`, `/role-planner`, `/role-plan-reviewer`, `/role-implementer`, `/role-code-reviewer`, and `/role-qa`. Each stage template directs Pi to the shared role file and workflow contract. Use a fresh session for each stage; name it with `/name <ticket>-<stage>` and pass the latest durable handoff as an argument.

## Account, provider, and economical model selection

Pi supports multiple providers and model catalogs. Choose an account and provider that the operator is authorized to use; no provider or model is forced by this project setting. Sign in with Pi's interactive flow, for example `/login openai-codex` for a ChatGPT Codex sign-in or `/login openai` for a ChatGPT sign-in. Pi's current subscription documentation lists ChatGPT Go, Plus, Pro, and Business access for its `openai` provider and ChatGPT plan limits for `openai-codex`. Provider availability and eligible models depend on the signed-in account. See [Pi subscriptions](https://docs.pi.dev/latest/subscriptions).

List models available to the authenticated provider and choose the least costly/lowest-usage model that can perform the role with its required tools. Keep the configured provider and model explicit when starting a session:

```sh
pi --list-models
pi --provider "$PI_SDL_PROVIDER" --model "$PI_SDL_MODEL" --thinking "$PI_SDL_THINKING"
```

Set those three `PI_SDL_*` variables in the local shell or operator-managed environment. `PI_SDL_THINKING` defaults to `low` for routine stages; raise it only when the chosen model supports it and the operator's usage limits permit it. The committed `.pi/settings.json` sets Pi's normal startup thinking level to `low`; Pi's default model remains configurable per user/account via `/model`, project/user settings, or the CLI flags above. Confirm the selected model with `/model` and `/session`, then make a short tool-using check appropriate to each role. Record resolved provider/model, thinking level, account type, and check result in setup notes without tokens or session contents.

Pi can use subscription sign-in, a provider API key, or a local model. Use only the method the operator authorized. Do not fall back to a separately billed API credential when subscription access or allowance is unavailable; record `blocked` and retain the handoff until an operator chooses an allowed path. Credentials are stored by Pi in its private agent directory or supplied by environment variables; never commit `auth.json`, keys, OAuth tokens, or reusable session data. See [Pi model selection](https://docs.pi.dev/latest/models), [providers](https://docs.pi.dev/latest/providers), and [CLI authentication](https://docs.pi.dev/latest/cli).

## Running stages

Only `apply`, `review-fixes` and `corrective-pr` create worktrees; run the other stages in the primary checkout on `main` without a worktree or branch. Start one fresh Pi session in the applicable checkout, choose the configured model, and invoke the corresponding slash command with the ticket/reference, change ID, exact revision, environment, or previous handoff as required. Every stage should write a durable machine-readable handoff conforming to `workflow/handoff.schema.json`; save it through a temporary file beside its destination and rename it into place. Never put secrets or full session transcripts in handoffs.

| Stage command | Role | Native entry point or gate |
| --- | --- | --- |
| `/intake` | BA | Use `grill-with-docs` if installed; wait for owner confirmation before tracker writes. |
| `/propose` | Planner | Invoke native `/skill:openspec-propose`; version the plan before review. |
| `/validate` | Plan reviewer | Run `openspec validate <change-id> --strict` at the exact plan revision; human approval follows. |
| `/apply` | Implementer | In the dedicated worktree run `python3 workflow/check-plan.py <change-id>`; only a zero exit permits native `/skill:openspec-apply-change`. |
| `/pr-review` | Code reviewer | Review current PR head and record its exact revision. |
| `/review-fixes` | Implementer | Check the plan gate before resuming edits, use the existing feature branch/PR, then request review again. |
| `/post-merge-qa` | QA | Verify the exact merged revision and record pass, failure, or blocker with repeatable evidence. |
| `/corrective-pr` | Implementer | Use a dedicated fix worktree; validate/reapprove a changed plan before implementing changed behavior. |
| `/closeout` | QA | Run native sync/archive through normal review, add QA/archive links, then close the ticket. |

For an explicit role-only session, use one of the `/role-*` commands and supply a stage in the arguments. Pi prompt templates expand `$@` to supplied arguments. A fresh role session is deliberate because Pi sessions preserve conversation and tool history; do not reuse a session across different tickets or roles when that would expose unrelated context.

## MCP and service adapters

Pi's built-in MCP support reads `.pi/mcp.json` for trusted project-local servers and `~/.pi/agent/mcp.json` for user-wide services. The opt-in examples in `.pi/sdlc-mcp.json.example` use Pi's documented `mcpServers` schema and current service commands. Copy only selected entries into `.pi/mcp.json`, remove their `"enabled": false` setting, and export their credential variables in the local process environment. Keep tokens in environment variables or Pi's OAuth storage; do not commit `.pi/mcp.json` when it has account-specific values. The example provides:

- **Gitea:** `gitea-mcp -t stdio`, with `GITEA_READONLY=true`; `gt` remains the ticket/PR write adapter.
- **Dokploy:** `npx -y @dokploy/mcp`, configured with the project URL, `minimal` preset, and environment redaction. Dokploy applies the API key user's permissions, so use a restricted account.
- **Docker:** `docker mcp gateway run --profile sdlc-qa`; create and verify that profile in Docker MCP Gateway first.
- **Playwright:** `npx -y @playwright/mcp@latest --isolated` for a dedicated browser session.
- **PinchTab:** `pinchtab mcp`, which uses its configured local PinchTab server. Install and configure PinchTab and its browser policy first.

All example entries are disabled. The example is not a claim that these optional binaries, profiles, accounts, or endpoints are already installed or verified in the operator's environment. After copying the selected entries, run `pi mcp list` and confirm each tool set and service operation before relying on it. A generic verified streamable HTTP service can also be added locally, for example:

```sh
pi mcp add --local <server-name> --url "$SERVICE_MCP_URL" --bearer-token-env-var SERVICE_MCP_TOKEN
pi mcp list
```

For a stdio adapter, use `pi mcp add --local <server-name> -- <executable> <arg>...`. Run `pi mcp list` and confirm the server is connected and exposes only the intended tools. Inspect `/mcp` inside Pi for the live session. See [Gitea MCP](https://pkg.go.dev/gitea.com/gitea/gitea-mcp), [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp), [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway), [Playwright MCP](https://github.com/microsoft/playwright-mcp), and [PinchTab's MCP agent guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md) for current install and server details.

| Service | Pi path for this workflow | Verification |
| --- | --- | --- |
| Gitea | Use `gt` for ticket and PR writes as described in `workflow/setup.md`. The example uses the official Gitea MCP server in read-only mode. | `gt doctor`, `gt issue list --limit 1`, `gt pr list --limit 1`; then `pi mcp list` and read the configured repository/known PR if MCP is enabled. Never retry a timed-out write without tracker reconciliation. |
| Dokploy | The example runs the documented `@dokploy/mcp` package using the configured Dokploy endpoint and injected `DOKPLOY_API_KEY`. Restrict the key's permissions and tool preset. | `pi mcp list`; inspect test-environment status/logs and verify the reported revision. Preview deployment needs project authorization. |
| Docker | The example calls Docker MCP Gateway over stdio with the `sdlc-qa` profile. Create a profile containing only approved test-service tools. | Inspect its live tool list, then run the Compose startup, status, logs, and cleanup smoke check from `workflow/setup.md`; confirm the test containers stopped. Use Compose for uncovered actions. |
| Browser QA | The example offers isolated Playwright and PinchTab stdio adapters. Keep browser state/accounts dedicated to testing. | `pi mcp list`, navigate to a permitted test host and make an assertion; record the tool and redacted evidence. |
| Desktop QA | Pi MCP setup does not select a desktop automation system. Use the project's authorized desktop tool through its documented CLI/MCP adapter if one exists. | Record the native UI tool and smoke-test result; mark required cases blocked if it is unavailable. |

Do not guess an MCP endpoint or use a tool outside its configured scope. If a service's account, environment, endpoint, or server is not available during setup, record the missing prerequisite and leave dependent stages blocked. Shared setup includes current service documentation links and expected checks in `workflow/setup.md`.

## Verification checklist

1. From the target project root, confirm `pi --version`, OpenSpec initialization, and `openspec list`.
2. Trust the reviewed project resources, run `/reload`, and check the nine stage and six role prompt names in `/` completion.
3. Run `pi auth check --provider <provider> --json`, `pi --list-models`, and a short low-thinking prompt with the configured model. Confirm it can inspect a repository file and run an allowed read-only command. If account access is missing, record it as blocked; do not switch to separately billed access without authorization.
4. For each selected MCP adapter, run `pi mcp list`, inspect `/mcp`, and do its service-specific read/smoke check. Omit unselected services from project MCP config and record their status as not selected.
5. Exercise prompts with a harmless sample/reference to confirm `$@` arrives and the handoff fields are emitted. For `apply` or `review-fixes`, verify the prompt names the plan gate before any edit; use a valid operator approval and dedicated worktree for an actual apply run.
6. Read a saved handoff in a second fresh Pi session and confirm the next stage can resume without relying on the first session's transcript.

## References

- [Pi configuration](https://docs.pi.dev/latest/configuration), [prompt templates](https://docs.pi.dev/latest/prompt-templates), [settings](https://docs.pi.dev/latest/settings), [MCP servers](https://docs.pi.dev/latest/mcp)
- [OpenSpec supported tools](https://github.com/Fission-AI/OpenSpec/blob/main/docs/supported-tools.md)
- [Shared SDLC workflow contract](../README.md) and [local setup](../setup.md)
