# Proposal: sancor CLI

Tracker: obedlaws/supreme-invention#5 (Create sancor CLI for project setup, plan validation and approval). Related: #7 (release hosting).

## Why

Using simple-aisdlc means cloning this repository and running `install.py`, `approve-plan.py` and `check-plan.py` from it. `sancor` puts the workflow behind one installed command that works from any project directory, and it adds the setup steps that `workflow/setup.md` requires but nothing automates. It is also the base for Sanco, so its commands and file contracts must stay stable.

## What Changes

- Add the `sancor` Python package (Linux only), with bundled workflow, skill and harness assets. It does not need this repository at runtime.
- Add `sancor init [path] [--harness ...] [--dry-run] [--keep <path>]`: copies the shared workflow, skills and harness templates with the `install.py` conflict rules, then runs `openspec init --profile core --scope project` for the selected harnesses.
- Add `sancor validate <change-id>`: strict OpenSpec validation, `check-prerequisites.py`, and a task coverage check, reported together at the committed plan revision.
- Add `sancor approve <change-id> [--by <name>]`: writes the same approval record as `approve-plan.py`, and refuses an uncommitted plan.
- Add `sancor check <change-id>`: runs the apply gate (`check-plan.py`) and returns its exit code.
- Add `sancor doctor`: reports the versions of git, Python, `openspec`, the harness CLIs and optional `gt`.
- Add `sancor update`: shows a dry-run diff of the installed workflow and adapter files, then writes them while keeping project-edited files.
- Add `sancor --version`.
- Add a curl-and-bash Linux installer that creates a private virtualenv, verifies a SHA-256 checksum before installing, links `sancor` into `~/.local/bin`, upgrades on re-run and supports `--uninstall`.
- `install.py` keeps its CLI and output. Its logic moves into the package so both entry points run the same code.
- Update `README.md` and `workflow/setup.md` to document the install and the commands.

No breaking changes. Tracker commands (issues, PRs, `gt`) and running harness stages are out of scope; they belong to Sanco and the harness.

## Capabilities

### New Capabilities

- `sancor-project-setup`: project initialization, harness selection, updates, environment checks and version reporting.
- `sancor-plan-gate`: plan validation, approval recording and the apply gate, as commands over the existing workflow scripts.
- `sancor-install`: the Linux installer, its checksum verification, upgrade and uninstall behavior.

### Modified Capabilities

None. `openspec/specs/` is empty, and the existing scripts keep their behavior.

## Prerequisites

| Prerequisite | Type | Needed by | Owner | Supply step | Status |
| --- | --- | --- | --- | --- | --- |
| Release host and channel for `install.sh` and the package (#7 custom release server, or GitHub tagged releases). Until a release exists, the installer installs from `main`. | human decision | 4.1, 4.2, 7.1 | obedlaws | Confirm the host URL and the install-from-`main` fallback, and record them in the spec. | open |
| Decision on how `sancor update` tells a project edit from an outdated template (see design D2) | human decision | 2.4 | obedlaws | Approve the manifest approach or name an alternative in plan review. | open |
| Definition of the task coverage check run by `sancor validate` (see design D3) | human decision | 3.1 | obedlaws | Approve the proposed rule or name an alternative in plan review. | open |
| Package index access (PyPI or the release host) to build and install the package in CI and clean containers | access | 4.1, 5.4, 7.1 | obedlaws | Provide CI network access to the package index and release host. | open |
| CI runners with Docker or Podman for Debian/Ubuntu, Fedora and Arch images | environment | 5.4, 7.1 | obedlaws | Provision the runners and share their labels. | open |
| OpenSpec 2.4.2 in the CI images (installed at `~/.local/bin/openspec` locally) | environment | 2.2, 3.1, 5.3 | obedlaws | Install the pinned version in the CI image. | open |
| Harness CLIs (`claude`, `opencode`, `codex`, `pi`, `agy`) for a manual `doctor` check on real machines. Automated tests use stub executables. | environment | 2.3, 7.1 | operator | Install the CLIs on the verification machine, or accept stub-only tests for doctor. | open |
