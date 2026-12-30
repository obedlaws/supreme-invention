# Simple AI SDLC original requirements

This document is the starting brief for building a local, OpenSpec-driven software delivery workflow. A developer must be able to run each stage from a supported coding harness, inspect its output, and resume work on a ticket. The same stages and handoffs should support a future automated runner while preserving human approval of the plan and merge. The first release runs from the developer’s machine and can use configured remote services.

## R1. Requirements intake and tickets

For a new project, the business analyst (BA) reads its original requirements file and any relevant project docs. The BA asks focused questions about goals, users, behavior, scope, constraints, and acceptance criteria. Use `grill-with-docs` when available. Record answers, decisions, and deferred questions in a durable clarification record linked to the original file. Pause ticket creation for any scope that still depends on an unanswered question.

Once the owner confirms the clarified scope, the BA creates tickets in the configured tracker. Each ticket includes the outcome, scope, testable acceptance criteria, dependencies when relevant, and references to the requirements and decisions. Keep each ticket independently reviewable. The initial tracker is Gitea at `https://od.ibredencion.org/` through `gt`. Support a configurable tracker interface so GitHub or another platform can be added without changing the stages. Check `gt` compatibility during setup. The official CLI requires Gitea 28 or later, and the configured instance’s version remains to be verified. [Gitea CLI documentation](https://docs.gitea.com/cli/)

## R2. OpenSpec proposal and human approval

The implementation planner takes a ticket and runs the harness’s OpenSpec propose workflow. Produce one traceable OpenSpec change per ticket by default. Link the change and ticket in both directions. The proposal, design, spec deltas, and tasks should cover backend behavior, UI design where relevant, integration and data changes, and verification against the ticket’s acceptance criteria. When the review runs in another session or worktree, it must have access to the same versioned artifacts.

A separate plan reviewer runs `openspec validate <change-id> --strict` and reports the result. The plan reviewer also checks the `## Prerequisites` section with `workflow/check-prerequisites.py`, confirms that each external prerequisite has an owner and a supply step, and runs the non-interactive plan grill from `workflow/roles/plan-reviewer.md` against the plan. The reviewer also checks that the proposed behavior covers the ticket, that design decisions are clear, and that tasks and scenarios provide a credible way to verify the change. The human reviewer can request revisions or approve the plan. Record approval against the reviewed version of the planning artifacts. Material changes to the approved scope, design, or acceptance criteria send the plan back through validation and human review before the affected work proceeds. [OpenSpec commands](https://github.com/Fission-AI/OpenSpec/blob/main/docs/commands.md), [OpenSpec CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)

## R3. Implementation in a dedicated worktree

The implementation agent starts from the configured target branch in a dedicated Git worktree on a feature branch. It uses the approved OpenSpec change through the apply workflow, updates `tasks.md` as work is verified, and pushes to its feature branch. The primary checkout is available for the developer’s own work throughout the run. [OpenSpec commands](https://github.com/Fission-AI/OpenSpec/blob/main/docs/commands.md)

Use Ponytail in `ultra` mode to keep the implementation focused, Caveman to keep routine communication concise, and TDD with a red–green–refactor loop for behavior and regression changes. Follow SOLID and DRY where they make the code easier to change and maintain. Keep acceptance criteria, review evidence, and QA results complete when communication is terse. Graphify is optional for Claude Code when repository navigation warrants it. Its trigger and setup remain to be specified.

## R4. Pull request, review, and fixes

Open a PR from the feature branch into the configured target branch. Include the ticket, change ID, summary, verification results, and any known gaps. The code reviewer checks the PR against the approved plan and acceptance criteria, then records actionable findings ordered by **Critical**, **High**, **Medium**, and **Low** severity. Each finding gives its location, impact, and a proposed fix or verification step. The review includes a short plan for addressing the findings.

The implementation agent makes review fixes on the same feature branch, reruns relevant checks, and updates the PR with the disposition of each finding. The reviewer checks the updated revision. The human merge decision applies to the reviewed PR head after required checks pass. Resolve blocking findings before merging and record the disposition of deferred findings.

## R5. Post-merge QA and corrective work

After merge, a QA agent tests the exact merged revision in a configured local or staging environment. Translate ticket acceptance criteria and OpenSpec scenarios into test cases. Use Playwright MCP or PinchTab for browser flows, a suitable desktop automation tool for native desktop flows, and API or automated tests when applicable. Record the revision, environment, cases, results, and evidence sufficient to repeat a failed test. Report an unavailable environment or untested required case as blocked. [Playwright MCP](https://github.com/microsoft/playwright-mcp), [PinchTab MCP guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md)

If QA fails, link findings to the original ticket and merge revision. The implementation agent creates a dedicated fix worktree and fix branch from the current target branch, addresses the failure with regression coverage where applicable, and opens a linked fix PR. Run PR review and human merge approval again, then rerun QA for the affected criteria on the new merged revision. Revise the OpenSpec plan through R2 if the correction changes approved behavior. After QA passes, sync and archive the OpenSpec change through the repository’s normal review process and record QA and archive links before closing the ticket. [OpenSpec commands](https://github.com/Fission-AI/OpenSpec/blob/main/docs/commands.md)

## R6. Harnesses, commands, and model budgets

Support Claude Code, OpenCode, Codex, Pi, and Google Antigravity CLI. Each harness must expose the BA, planner, plan reviewer, implementer, code reviewer, and QA roles, along with discoverable commands, skills, or prompt entry points for intake, propose, validate, apply, PR review, review fixes, post-merge QA, corrective PRs, and closeout. Use shared role instructions and handoff formats with harness-specific adapters. Use separate role sessions or an explicit adapter where native subagents are unavailable. Preserve OpenSpec’s native propose and apply entry points wherever the harness provides them. [OpenSpec supported tools and CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)

| Harness | Account and model requirements |
| --- | --- |
| Claude Code | Use Claude Pro. Prefer an eligible Sonnet for planning and an eligible Haiku or other economical Pro model for routine roles. Exclude 5.6 versions from the Claude Code profile for now. Verify actual model availability for each role. [Claude Code documentation](https://code.claude.com/docs/en/overview) |
| OpenCode | Use OpenAI through ChatGPT Plus sign-in. Cap planning at an available Sol with medium reasoning. Prefer an available Luna or comparable economical model for other roles, with low effort where supported. [OpenCode providers](https://opencode.ai/docs/providers/) |
| Codex | Use ChatGPT Plus sign-in and the same Sol-medium planning ceiling and economical defaults as OpenCode. Resolve model names and reasoning settings for Codex separately. [Codex subscription access](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan), [Codex models](https://learn.chatgpt.com/docs/models?surface=cli) |
| Pi | Make the provider and model configurable. Use a low-usage default that can complete the role with the required tools. Use prompt templates, separate sessions, or extensions for role entry points and an MCP bridge where needed. [Pi documentation](https://pi.dev/) |
| Antigravity CLI | Run the workflow in Google’s official `agy` CLI. When a Google subscription is selected, verify Antigravity access and choose a Gemini model available to the signed-in account for each role. [Antigravity CLI reference](https://antigravity.google/docs/cli/reference/), [Antigravity plans](https://antigravity.google/docs/plans/) |

Validate model IDs, reasoning settings, and access in each signed-in harness during setup. Report unavailable models or exhausted allowance with a resumable status. Any fallback must stay within the configured cost and subscription constraints. Require explicit operator authorization to switch to separately billed API access.

## R7. Service integrations

Provide local setup instructions and per-harness MCP configuration or a documented, tested adapter for the following tools. Scope credentials and available tools to the work each role performs. Keep secrets in local credential storage or injected environment variables. Keep reports and evidence free of credentials and session data.

| Service | Initial use |
| --- | --- |
| Gitea | `https://od.ibredencion.org/`. Use `gt` for the primary ticket and PR workflow. Expose Gitea MCP for configured repository and review access. [Gitea MCP](https://gitea.com/gitea/gitea-mcp) |
| Dokploy | `https://dok.ibredencion.org/`. Use MCP for configured test-environment status and logs, and for preview deployments when authorized. [Dokploy MCP](https://docs.dokploy.com/docs/core/mcp) |
| Docker | Provide a Docker MCP integration for the local test-service actions the chosen server supports. Document the Docker or Compose command path for any required actions outside that coverage. Verify container startup, logs, and cleanup against the selected setup. [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway) |
| Browser and desktop QA | Provide Playwright MCP and PinchTab as configurable browser options. Select the desktop tool per project when native UI testing is required. Use dedicated test sessions and accounts. [Playwright MCP](https://github.com/microsoft/playwright-mcp), [PinchTab MCP guide](https://github.com/pinchtab/pinchtab/blob/main/docs/guides/mcp-agents.md) |

## R8. Local operation and future automation

Provide a local setup guide with a prerequisite check for Git, OpenSpec, the harness and its model access, the tracker, and any selected QA integrations. The operator can run and rerun one stage at a time and inspect its outcome. Each stage must emit a machine-readable handoff with the project and ticket reference, OpenSpec change ID once assigned, stage and status, relevant artifact references, branch or revision, PR link when available, and the next action or blocker. Keep human decisions and the version they apply to in the handoff or a linked record.

Persist ticket and PR identifiers so retries can find existing records after interruptions. If an external write has an uncertain outcome, check the tracker before retrying it. Keep separate branches and worktrees for concurrent tickets. A future runner should be able to invoke these stages, resume from saved state, and wait for recorded approvals. Selection of the runner, triggers, and unattended authentication belongs to that later work.

## Initial release acceptance

- A developer can follow the setup guide and take a sample project from an original requirements file through a Gitea ticket, OpenSpec review and approval, implementation, PR review, human-approved merge, QA, and closeout.
- An unapproved or materially revised plan cannot advance through the implementation entry point. A stale PR review triggers review of the current head before merge.
- A post-merge QA failure produces a linked fix branch and PR. Repeating an interrupted stage reuses its existing ticket or PR. A blocked test leaves QA pending with a documented reason.
- Each supported harness can invoke its roles and commands, read a handoff from another harness, and access its configured integrations or documented adapters. The configured model and effort resolve under the relevant account.
- When Google subscription access is selected, Antigravity CLI can run the workflow with a Gemini model available to the signed-in account.

## Questions for the initial assessment

- Which Gitea owner and repository should host the pilot, and which branch should receive PRs?
- Which review severities block merge, and who can approve or defer a finding?
- Which local or Dokploy staging environment should QA use, and which desktop tool is needed for the pilot?
- Which revisions of the third-party skills should be used, when should Graphify run, and which economical provider and model should Pi use?
- Will the pilot use a Google subscription for Antigravity CLI, and which eligible Gemini models should it use for planning and routine roles?
