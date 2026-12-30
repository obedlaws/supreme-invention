# Simple AI SDLC

A local, OpenSpec-driven workflow for Claude Code, OpenCode, Codex, Pi and Google Antigravity CLI. Each adapter exposes six roles and nine stages using the the shared handoff format and a simple, revision-specific plan approval command.

## Install into a project

### sancor (Linux)

`sancor` runs the workflow from any directory of a git project. Install a tagged release, then set up a project:

```sh
curl -fsSL https://<host>/install.sh | bash -s -- --version <tag>
sancor doctor
sancor init --dry-run   # from a project directory; lists files, writes nothing
sancor init
```

| Command | Purpose |
| --- | --- |
| `sancor init [path] [--harness ...] [--dry-run] [--keep <path>]` | Install the workflow, skills and harness adapters, then run OpenSpec setup |
| `sancor update [path] [--dry-run] [--yes]` | Show and apply changes to installed workflow files, keeping files the project edited |
| `sancor validate <change-id> [path]` | Strict OpenSpec validation, prerequisites check and task coverage |
| `sancor approve <change-id> [--by <name>]` | Record approval of a committed plan |
| `sancor check <change-id> [path]` | Apply gate; exit 0 means apply may run |
| `sancor doctor` | Report git, Python, OpenSpec, harness CLI and `gt` versions |
| `sancor --version` | Print the sancor and bundled workflow versions |

`sancor init` stops before copying when a file conflicts. Re-run with `--keep <path>` for each file you merged by hand. To remove sancor, run `bash install.sh --uninstall`; it removes only the sancor install and no project files.

### From this repository

Point the repository installer at an existing project directory. Use `--dry-run` to preview the files. It is the same logic `sancor init` uses.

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
