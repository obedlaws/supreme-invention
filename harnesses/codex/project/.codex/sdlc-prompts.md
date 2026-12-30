# Codex SDLC stage prompts

Run one stage in one fresh Codex session. Read `workflow/README.md` and the
matching shared role file. Replace bracketed values with project references.
Pass the JSON handoff to the next session. Only `apply`, `review-fixes` and `corrective-pr` create a worktree; the other stages run in the primary checkout on `main`.

- `intake`: “Run stage `intake` for [requirements path]. Use the `ba` custom
  agent and follow `workflow/roles/ba.md`.”
- `propose`: “Run stage `propose` for [ticket]. Use `planner` and
  `workflow/roles/planner.md`. Invoke `$openspec-propose`.”
- `validate`: “Run stage `validate` for [ticket], change [change-id], plan
  revision [revision]. Use `plan_reviewer` and
  `workflow/roles/plan-reviewer.md`; run `openspec validate <change-id>
  --strict` and `python3 workflow/check-prerequisites.py <change-id>`, and run the plan grill from `workflow/roles/plan-reviewer.md` with the human, one question at a time, after the checks.”
- `apply`: “Run stage `apply` for [ticket] and [change-id], using [approval
  record]. Use `implementer` and `workflow/roles/implementer.md`. In the
  implementation worktree, run `python3 workflow/check-plan.py <change-id>
  <approval.json>` first. Only on exit status 0, invoke
  `$openspec-apply-change`.”
- `pr-review`: “Run stage `pr-review` for [PR]. Use `code_reviewer` and
  `workflow/roles/code-reviewer.md`; inspect the current PR head.”
- `review-fixes`: “Run stage `review-fixes` for [PR] and [findings]. Use
  `implementer` and `workflow/roles/implementer.md`.”
- `post-merge-qa`: “Run stage `post-merge-qa` for [ticket], merged revision
  [revision], environment [environment]. Use `qa` and `workflow/roles/qa.md`.”
- `corrective-pr`: “Run stage `corrective-pr` for [ticket], QA evidence
  [reference], merge revision [revision]. Use `implementer` and
  `workflow/roles/implementer.md`.”
- `closeout`: “Run stage `closeout` for [ticket], passing QA [reference] and
  archive [reference]. Use `qa` and `workflow/roles/qa.md`.”

Submit the selected prompt in Codex. Use the agent picker or tell Codex which named custom agent to use. Invoke `$openspec-propose` and `$openspec-apply-change` for native OpenSpec work.
