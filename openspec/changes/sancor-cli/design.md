# Design: sancor CLI

## Context

The workflow's logic already exists as standalone scripts: `install.py` at the repository root, and `workflow/approve-plan.py`, `workflow/check-plan.py` and `workflow/check-prerequisites.py`, which projects receive as copies. Each stage's checks run from the project root. `sancor` must call this logic and not fork it, and must work from any subdirectory of a git project with nothing else installed except Git, Python 3.10+ and the tools the commands wrap.

## Goals / Non-Goals

Goals: one entry point for setup, validation, approval, gating and updates; the same files and conflict rules as `install.py`; stable command output and exit codes for Sanco.

Non-goals: Windows; tracker operations; running harness stages; changing the approval record format or the handoff schema.

## Decisions

**Package layout.** A `sancor` package in `src/sancor/` with `pyproject.toml` at the repository root. The bundled assets (`workflow/`, `skills/`, `harnesses/`) are included into the wheel at build time through build configuration, so the repository keeps one copy of each file. Installed files are read through `importlib.resources`.

**Shared install logic (D0).** `collect_files` and `install` move from `install.py` into `sancor/install.py` unchanged in behavior. `install.py` becomes a thin wrapper that imports them. Its arguments, messages and exit codes stay the same, and the existing `--dry-run` and `--keep` behavior is covered by tests before the move.

**Running workflow scripts (D1).** `approve`, `check` and `validate` run the bundled `workflow/*.py` scripts as subprocesses with the working directory set to the project root, and pass through their exit codes and messages. The scripts resolve the project from the working directory, so they behave the same whether run by `sancor` or by hand. Importing them was rejected: they are scripts with module-level side effects and their own `main()`, and importing them would make `sancor` depend on their internals. `check-prerequisites.py` is run with `--root <project>`.

**Project root.** Every command resolves the root with `git rev-parse --show-toplevel` from the given path or the working directory. Outside a git repository, the command stops with a message that names `git init` as the next step.

**Init order (D7).** `init` runs its checks first: git repository, `openspec` on `PATH`, and a clean conflict scan. Only then does it copy files, and only then does it run `openspec init --profile core --scope project --tools <list>`. A missing `openspec` therefore stops before any file is written. The harness-to-tool map is `claude-code`→`claude`, `opencode`→`opencode`, `codex`→`codex`, `pi`→`pi`, `antigravity`→`antigravity-cli`. An existing OpenSpec project is updated with `openspec update` instead of `init`. Before the first release, check for any path that both `install.py` and `openspec init` write (for example `.claude/skills/openspec-*`) and treat an overlap as a conflict.

**Update and edited files (D2, open).** `update` must tell a file the project has edited from a file that only differs from a newer template. `install.py`'s rule (any difference is a conflict) cannot do this, because every update would conflict. Recommendation: `init` and `update` write `.sancor/manifest.json`, which maps each installed path to the SHA-256 of the content sancor wrote. `update` treats a file as project-edited when its hash differs from the manifest entry, and it skips such files unless `--keep` names them. This adds one file that `install.py` does not write, so the acceptance test for `init` compares template files only. Alternative: no manifest, and `update` shows a diff for every changed file and asks for `--keep` per file. This is simpler but makes every update a manual merge.

**Task coverage check (D3, open).** The issue names this check without defining it. Recommendation: parse the change's delta specs for `### Requirement:` and `#### Scenario:` headings, and fail when a requirement title does not appear in `tasks.md`. Print each requirement with its task IDs, so the plan reviewer sees traceability. This is structural only; the reviewer still judges whether the tasks verify the behavior.

**Validation report (D8).** `validate` runs its three checks in order and does not stop at the first failure, so one run shows every gap. Each check prints a section header, its output and its status. The exit code is non-zero when any check fails.

**Approval and gate.** `approve` refuses an uncommitted plan through `approve-plan.py`'s existing check, so the behavior matches. `check` returns the exit code of `check-plan.py` unchanged. Both read the approval from the primary checkout, so they work from a worktree.

**Installer.** `install.sh` is POSIX sh with bash-only features avoided where possible. It checks for `git` and Python 3.10+ before doing anything, creates `~/.local/share/sancor/venv`, installs the package from the release (or `main` until a tag exists, see D4), verifies the package's SHA-256 against the checksum published next to the script before installing it, links `sancor` into `~/.local/bin`, and warns when that directory is not on `PATH`. Re-running upgrades in place. `--uninstall` removes the venv and the link and nothing else. Checksum verification happens before `pip install` so a mismatch installs nothing.

**Release host (D4, open).** The issue proposes tagged GitHub releases; #5's comment defers hosting to #7 (a custom Go release server). The installer URL is a single variable in the script so the host can change without other edits. This is a prerequisite.

**Errors (D5).** Every failure names the missing prerequisite and the next command to run, for example `openspec not found: install it, then run sancor doctor`.

**Exit codes.** `0` success; `1` a check or conflict failed; `2` usage error. `check` keeps `check-plan.py`'s codes.

## Risks / Trade-offs

- Moving install logic from `install.py` could change its output. Mitigation: characterization tests against the current output before the move.
- `openspec init` output may change between versions. Mitigation: pin the verified version (2.4.2) in `doctor` and in the CI image.
- A bundled copy of the workflow can drift from the repository. Mitigation: build the package from the same directories, and test that the wheel contains every file `install.py` would copy.
- The manifest (D2) adds a file to projects. It is visible in review and can be removed by the owner before approval.

## Verification

Unit tests for each command, including dry-run, conflict and `--keep` paths. A smoke test runs `init`, `validate`, `approve` and `check` in a throwaway git repository, with one fixture change that lacks `## Prerequisites` and one that has it. The installer is tested in clean Debian/Ubuntu, Fedora and Arch containers. The acceptance criteria in the ticket are checked one by one and the evidence is recorded in the handoff.
