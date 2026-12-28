# Simple AI SDLC

A local, OpenSpec-driven workflow for Claude Code, OpenCode, Codex, Pi and Google Antigravity CLI. Each adapter exposes six roles and nine stages using the the shared handoff format and a simple, revision-specific plan approval command.

## Install into a project

From this repository, point the installer at an existing project directory. Use `--dry-run` to preview the files.

```sh
python3 install.py /path/to/project all --dry-run
python3 install.py /path/to/project all
```

You can select individual adapters with `claude-code`, `opencode`, `codex`, `pi`, or `antigravity`. The installer stops before copying if it encounters a conflict. After merging a conflicting file with the corresponding `project/` template, rerun with `--keep <project-relative-path>` for each file you merged. For example, use `--keep .codex/config.toml` to use the project's merged Codex settings.

Then follow [local setup](workflow/setup.md), including OpenSpec initialization and account and integration checks. Select the harness instructions from the table below or open the installed copy under `workflow/harnesses/`.

The installer bundles Ponytail, TDD, and Grill With Docs for project use. See the [skill revisions and stage usage](workflow/skills.md).

| Harness | Configuration and entry points |
| --- | --- |
| Claude Code | [Claude Code](harnesses/claude-code/README.md) |
| OpenCode | [OpenCode](harnesses/opencode/README.md) |
| Codex | [Codex](harnesses/codex/README.md) |
| Pi | [Pi](harnesses/pi/README.md) |
| Google Antigravity CLI | [Antigravity CLI](harnesses/antigravity/README.md) |

[Workflow and handoffs](workflow/README.md) · [Original requirements](docs/original-requirements.md)
