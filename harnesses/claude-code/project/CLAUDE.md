# Project SDLC workflow

This project uses the shared, versioned workflow contract in `workflow/README.md`. Use one stage at a time and pass the latest JSON handoff to the next role. Before acting, read the named role file under `workflow/roles/` and the stage contract.

## Stage entry points

- Intake: `/sdlc-intake` with the original requirements reference.
- Propose: `/sdlc-propose` to prepare context, then use native `/openspec-propose`.
- Validate: `/sdlc-validate`.
- Apply: `/sdlc-apply` to check the human approval gate, then use native `/openspec-apply-change`.
- PR review: `/sdlc-pr-review`.
- Review fixes: `/sdlc-review-fixes`.
- Post-merge QA: `/sdlc-post-merge-qa`.
- Corrective PR: `/sdlc-corrective-pr`.
- Closeout: `/sdlc-closeout`.

Use the matching named subagent in `.claude/agents/` for a separate role session when useful. Skills do not replace or bypass the shared role instructions. Keep human plan and merge approval explicit and revision-specific. Do not infer approval from a passing check.

## Project safety and services

Use `.mcp.json` only for configured MCP servers. Keep tokens in local environment variables or credential helpers; never commit secrets or include credentials/session state in handoffs and evidence. Use `gt` as the authoritative Gitea ticket and PR adapter. MCP access supplements it for configured reads. Treat Dokploy deployment tools as unavailable unless the operator has explicitly authorized the target environment.

Follow project-specific build, test, and verification instructions. Do not claim that a stage passed when a required service, model, approval, environment, or test is unavailable; emit the shared resumable handoff with the blocker.
