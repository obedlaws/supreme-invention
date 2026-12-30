## 1. Package and shared logic

- [ ] 1.1 Add `pyproject.toml` and `src/sancor/` with a `sancor` console entry point, Python 3.10+ (requirement: Project root resolution)
- [ ] 1.2 Include `workflow/`, `skills/` and `harnesses/` in the built package as package data, without copying them in git (requirement: Shared logic)
- [ ] 1.3 Add characterization tests for `install.py` dry-run, conflict, `--keep` and output, then move `collect_files` and `install` into `sancor/install.py` and make `install.py` a thin wrapper with unchanged output (requirement: Project initialization)
- [ ] 1.4 Add the project-root helper using `git rev-parse --show-toplevel` with the `git init` error message (requirement: Project root resolution)
- [ ] 1.5 Add a helper that runs a bundled `workflow/*.py` script with the working directory set to the project root and passes through its exit code and output (requirement: Shared logic)

## 2. Project setup

- [ ] 2.1 Implement `sancor init` with `--harness`, `--dry-run` and `--keep`, the harness-to-tool map, and the conflict scan that runs before any write (requirements: Project initialization, Harness selection)
- [ ] 2.2 Run `openspec init --profile core --scope project --tools <list>` after the copy, use `openspec update` for an existing OpenSpec project, and fail before writing when `openspec` is missing (requirement: Project initialization)
- [ ] 2.3 Implement `sancor doctor` with version reporting and the required and optional tool rules (requirement: Environment check)
- [ ] 2.4 Implement `sancor update` with the dry-run diff and the edit protection from the approved design decision D2 (requirement: Update with edit protection)
- [ ] 2.5 Implement `sancor --version` (requirement: Version reporting)

## 3. Plan gate

- [ ] 3.1 Implement `sancor validate`: strict OpenSpec validation, `check-prerequisites.py`, and the task coverage check from the approved design decision D3, reported in one run (requirements: Plan validation report, Shared logic)
- [ ] 3.2 Implement `sancor approve [--by]` through `approve-plan.py`, with its uncommitted-plan refusal (requirement: Plan approval)
- [ ] 3.3 Implement `sancor check` through `check-plan.py`, returning its exit code unchanged (requirement: Apply gate)

## 4. Linux installer

- [ ] 4.1 Write `install.sh` with the git and Python checks, the private virtualenv, the `~/.local/bin` link and the PATH warning, reading the release host from one variable (requirements: Installer prerequisites, Installation, Version pinning and upgrade)
- [ ] 4.2 Publish the SHA-256 checksum next to the script, verify the package before `pip install`, and implement `--uninstall` (requirements: Checksum verification, Uninstall)

## 5. Tests

- [ ] 5.1 Unit tests for each command, including the dry-run, conflict and `--keep` paths
- [ ] 5.2 Keep `workflow/tests/test_check_prerequisites.py` passing
- [ ] 5.3 Smoke test that runs `init`, `validate`, `approve` and `check` in a throwaway git repository, with a fixture change without `## Prerequisites` and one with it
- [ ] 5.4 CI job that runs the tests and the installer in clean Debian/Ubuntu, Fedora and Arch containers

## 6. Documentation

- [ ] 6.1 Update `README.md` and `workflow/setup.md` with the install and the commands, and point `setup.md` to `sancor` where it names the scripts

## 7. Acceptance verification

- [ ] 7.1 Check each acceptance criterion in the ticket #5 on a clean container, record the evidence in the implementation handoff, and confirm `sancor doctor` output on a real machine
