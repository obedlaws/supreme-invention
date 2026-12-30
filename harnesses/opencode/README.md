# OpenCode harness adapter

This adapter installs OpenCode project agents and stage slash commands. It shares the repository's role prompts and handoff contract under `workflow/roles/` and `workflow/README.md`. Run one stage in a fresh OpenCode session and pass its ticket/project reference and latest handoff to the command.

## Prerequisites

- Git and OpenCode v2 installed and working in the target project.
- Node.js/npm only if the chosen OpenSpec CLI installation requires them; the OpenSpec CLI itself must be installed and configured in the project.
- A ChatGPT Plus account with OpenAI sign-in available in OpenCode.
- `gt` installed and configured for the selected Gitea instance, with the project owner/repository and target branch known.
- Python 3 for the shared approval gate.
- Credentials and environment access for whichever Gitea, Dokploy, Docker, browser and desktop integrations the project selects.

Install shared workflow and OpenCode files with the repo installer, for example `python3 install.py /path/to/project opencode`. OpenCode discovers project settings and files under `.opencode/`. Confirm generated paths are `.opencode/opencode.jsonc`, `.opencode/agents/`, and `.opencode/commands/sdlc/`.

## Sign in and select models

In a terminal at the project root, run `opencode auth login openai`, or launch OpenCode and use `/connect`, choose OpenAI, and choose **Sign in with ChatGPT**. OpenCode documents ChatGPT Plus/Pro sign-in as using the subscription allowance rather than an OpenAI API key. Do not configure an API key or separately billed access as a fallback without explicit operator authorization. Credentials are handled by OpenCode's local auth store; do not put them in this repository.

The template recommends `openai/gpt-6.2-sol#medium` for planning, and `openai/gpt-6-luna#low` for routine work. These are OpenCode catalog identifiers; the signed-in account may not have access to every listed model or variant. Immediately after sign-in, run `/models` and select each configured model/variant to verify access. The template uses per-command model overrides because OpenCode stores the selected model separately from the selected primary agent. Recheck the model shown in each newly opened role session; changing/selecting an agent alone does not replace a model already stored in a session. If an ID/variant is unavailable or allowance is exhausted, leave the stage resumable and report it as blocked. An operator may choose an available Sol at medium for planning and an economical Luna or comparable model at low for other roles, within subscription constraints. Do not switch to API billing.

## Roles and stage entry points

The six project agents map to shared roles: `sdlc-ba` → BA, `sdlc-planner` → planner, `sdlc-plan-reviewer` → plan reviewer, `sdlc-implementer` → implementer, `sdlc-code-reviewer` → code reviewer, `sdlc-qa` → QA. Each agent reads the shared role file at runtime. The plan and code reviewers have file-edit permission denied. Capture their emitted JSON under `docs/handoff/`, creating the directory with `mkdir -p docs/handoff` if needed.

Use the following slash commands, supplying the ticket/change/PR/revision and latest handoff as arguments:

| Stage | OpenCode command | Role |
| --- | --- | --- |
| Intake | `/sdlc/intake` | BA |
| Propose | `/sdlc/propose` | Planner |
| Validate | `/sdlc/validate` | Plan reviewer |
| Apply | `/sdlc/apply` | Implementer |
| PR review | `/sdlc/pr-review` | Code reviewer |
| Review fixes | `/sdlc/review-fixes` | Implementer |
| Post-merge QA | `/sdlc/post-merge-qa` | QA |
| Corrective PR | `/sdlc/corrective-pr` | Implementer |
| Closeout | `/sdlc/closeout` | QA |

OpenCode commands run as their declared primary agent and model. Start a fresh role session for each stage, confirm the active model with `/models`, and pass the most recent handoff explicitly. If you change a verified fallback model, update both the agent entry and the commands that use it.

The `propose` and `apply` stage commands direct the role to OpenSpec's native workflow. With OpenSpec 2.4.2 the commands load the native `openspec-propose` and `openspec-apply-change` skills. OpenCode can load skills via the skill tool or an explicit `@skill-id` mention. In projects using older OpenSpec command templates, use the native command surfaced by the installed release. Before apply, the implementer must create/resume its dedicated worktree and run `python3 workflow/check-plan.py <change-id>` there. A failed gate blocks implementation. Only `apply`, `review-fixes` and `corrective-pr` create worktrees. `propose`, `validate` and `pr-review` run in the primary checkout on `main` without a worktree or branch. OpenSpec does not replace the human plan-approval or merge decisions.

## Integrations

OpenCode supports local and remote MCP servers in project config. Add only the integrations selected for this project and scope each server's tools and credentials to the role. Merge the selected entries from the installed `.opencode/sdlc-mcp.json.example` into `mcp.servers` in `.opencode/opencode.jsonc`. Install the corresponding local binaries, inject credentials through the environment and use narrow service permissions. Create the `sdlc-qa` Docker profile or substitute an existing profile. For PinchTab, start a dedicated `pinchtab bridge` first and verify it with `pinchtab health`.

- **Gitea:** keep ticket and PR writes on the configured `gt` CLI adapter required by the shared workflow. Where a Gitea MCP server is selected, add it under `mcp.servers` in `.opencode/opencode.jsonc` using a remote URL or the server's documented local command, and use environment substitution such as `{env:GITEA_TOKEN}` for a bearer credential. Check the Gitea MCP project's current auth/setup instructions and verify only configured repository/review operations. Never put a token literal in JSONC.
- **Dokploy:** add the selected Dokploy MCP server using its current official connection instructions. Scope it to environment status/logs and preview actions that the operator has authorized. Do not enable deployment writes merely to run QA.
- **Docker:** use a selected Docker MCP Gateway/server for the operations it supports. Keep a documented Docker/Compose CLI route for uncovered startup, log, or cleanup actions. Verify startup, logs, and cleanup on the local project before relying on this integration.
- **Browser/desktop QA:** configure Playwright MCP and/or PinchTab according to their current project instructions. Use dedicated test accounts and sessions. Select a desktop automation tool per project if native UI flows are required. Record exact tool and environment in the QA handoff.

Remote MCP syntax (fill with the server's actual endpoint and approved auth scheme):

```jsonc
{
  "mcp": {
    "servers": {
      "selected-service": {
        "type": "remote",
        "url": "https://mcp.example.invalid/mcp",
        "disabled": true
      }
    }
  }
}
```

For a local server, OpenCode uses `{"type":"local","command":["executable","arg"]}`. It supports `{env:NAME}` in JSON strings. Use `opencode mcp list` and the `/mcps` view to inspect connection/auth status. Leave unconfigured services out of the project file rather than inserting placeholder hosts.

## Verification

After installation and authentication:

1. Run `opencode --version` and `openspec --version`; verify OpenSpec is initialized and `openspec validate <change-id> --strict` works for a real change.
2. Run `/models`; verify planner Sol medium and routine Luna low selections are available to the account, then test a harmless prompt in fresh sessions for each configured model.
3. Run `opencode mcp list` and `/mcps` for each selected server. Verify required role-specific operations and credential scoping; mark unavailable service operations as blocked in the handoff.
4. Confirm each `/sdlc/...` command is listed/discoverable and selects the expected agent and model. Check that `/sdlc/validate` and `/sdlc/pr-review` cannot edit files.
5. Run `python3 workflow/check-plan.py <change-id>` in the implementation worktree with a valid operator-controlled approval record and with a deliberately stale/mismatched test record only if the project operator has provided such fixtures. A nonzero result must prevent the apply command from proceeding.
6. Dry-run the installer into an empty temporary project, then inspect a regular project install for conflicting custom files before installation.

Account model availability, Gitea version/credentials, service endpoints and MCP operation coverage are setup-time checks. Record unavailable items as resumable blockers, not as verified integrations.

## Official references

- [OpenCode configuration](https://opencode.ai/docs/config/)
- [OpenCode agents](https://opencode.ai/docs/agents/)
- [OpenCode commands](https://opencode.ai/docs/commands/)
- [OpenCode providers and ChatGPT sign-in](https://opencode.ai/docs/providers/)
- [OpenCode models and reasoning variants](https://opencode.ai/docs/models/)
- [OpenCode MCP servers](https://opencode.ai/docs/mcp-servers/)
- [OpenSpec commands](https://github.com/Fission-AI/OpenSpec/blob/main/docs/commands.md)
- [OpenSpec supported tools](https://github.com/Fission-AI/OpenSpec/blob/main/docs/supported-tools.md)
- Service references: [Gitea MCP](https://gitea.com/gitea/gitea-mcp), [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp), [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway), [Playwright MCP](https://github.com/microsoft/playwright-mcp), [PinchTab MCP guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md).
