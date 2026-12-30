---
description: Review the current PR head against the approved plan and acceptance criteria
agent: sdlc-code-reviewer
model: openai/gpt-6-luna#low
---
Run shared workflow stage `pr-review`. Read `workflow/README.md` and `workflow/roles/code-reviewer.md`. Verify the current PR head and compare it with the approved plan and acceptance criteria. Return findings ordered Critical, High, Medium, Low, each with location, impact, and fix/verification, plus finding disposition and reviewed head. Do not edit files. Do not create a worktree or branch; fetch the PR head without checking it out. PR, approved revision, ticket and latest handoff: $ARGUMENTS
