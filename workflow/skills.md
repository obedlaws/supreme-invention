# Bundled skills

The project installer copies the pinned skill files and their licenses. Claude Code uses `.claude/skills/`. OpenCode, Codex, Pi, and Antigravity CLI use `.agents/skills/`. Restart the harness or reload its skills after installation. For a project with an existing copy of a skill, reconcile it using the installer’s `--keep` option and verify that its companion files are present.

| Skill | Workflow use |
| --- | --- |
| `grill-with-docs` | Use during requirements intake. Load `grilling` and `domain-modeling` for the interview and decision documentation. Save the clarification record and wait for owner confirmation before creating tickets. Do not run it interactively during `validate`; the plan reviewer runs the non-interactive plan grill in `roles/plan-reviewer.md` instead. |
| `ponytail` | Use `ultra` in implementation, review fixes, and corrective PR stages. Apply it within the approved scope and keep verification and evidence complete. |
| `tdd` | Use during behavior and regression changes. Test through the public seams covered by the approved plan or review findings. Start with a failing test, make it pass, then refactor while it stays green. Consult the bundled `codebase-design` skill when needed. |

The shared role instructions select the skills during stage work. Use the harness’s skill loader or read the installed `SKILL.md` and any referenced files when explicit invocation requires the operator. With Ponytail’s Markdown skill loaded, supply `ultra` as the mode for that session. The bundle contains Markdown skill files and licenses.

## Upstream revisions

- Ponytail is pinned to `c01848810e995f356b91dfcf5d1d24fa8c5dda67`. [DietrichGebert/ponytail skill](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail)
- TDD, Grill With Docs, and their companion skills are pinned to `e81f97660af0bebfdbf2e23db6a71f7dfcb9a659`. This TDD revision retains refactoring in the test loop. [Matt Pocock’s skills](https://github.com/mattpocock/skills/tree/e81f97660af0bebfdbf2e23db6a71f7dfcb9a659/skills)
