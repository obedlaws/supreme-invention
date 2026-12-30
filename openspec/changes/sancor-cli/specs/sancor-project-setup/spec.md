## ADDED Requirements

### Requirement: Project root resolution
Every `sancor` command SHALL resolve the project root with `git rev-parse --show-toplevel` from the given path or the current directory, so it works from any subdirectory of a git project. Outside a git repository, the command SHALL exit non-zero and name `git init` as the next step.

#### Scenario: Run from a subdirectory
- **WHEN** a user runs `sancor init` from a subdirectory of a git project
- **THEN** the command SHALL operate on the project root

#### Scenario: Run outside git
- **WHEN** a user runs `sancor init` in a directory that is not in a git repository
- **THEN** the command SHALL exit non-zero without writing any file and name `git init` as the next step

### Requirement: Project initialization
`sancor init [path] [--harness ...] [--dry-run] [--keep <path>]` SHALL install the shared workflow, skills and the selected harness adapters (default all) with the same files and conflict rules as `install.py <project> all`. It SHALL run `openspec init --profile core --scope project` with the tool list that matches the selected harnesses. It SHALL check `openspec` and the conflict set before writing any file.

#### Scenario: Dry run writes nothing
- **WHEN** a user runs `sancor init --dry-run` in a git project
- **THEN** the command SHALL list the files that `install.py <project> all --dry-run` would copy and SHALL write no file

#### Scenario: Init matches the installer
- **WHEN** a user runs `sancor init` in an unrelated git project
- **THEN** the template files written SHALL equal those written by `install.py <project> all`, and `openspec list` SHALL run in that project

#### Scenario: Conflict stops before copying
- **WHEN** a target file exists with different content
- **THEN** `sancor init` SHALL report the conflicting paths, copy no file, and exit non-zero

#### Scenario: Keep resolves a conflict
- **WHEN** a user re-runs `sancor init --keep <path>` for each conflicting path
- **THEN** the remaining files SHALL be copied and the kept files SHALL be left unchanged

#### Scenario: Missing openspec stops early
- **WHEN** `openspec` is not on `PATH`
- **THEN** `sancor init` SHALL exit non-zero before writing any file and name `sancor doctor` as the next step

### Requirement: Harness selection
`sancor init` SHALL accept any of `claude-code`, `opencode`, `codex`, `pi`, `antigravity`, and SHALL map each to its OpenSpec tool name (`claude`, `opencode`, `codex`, `pi`, `antigravity-cli`) when it runs `openspec init`.

#### Scenario: One harness selected
- **WHEN** a user runs `sancor init --harness codex`
- **THEN** only the Codex adapter files SHALL be copied and `openspec init` SHALL receive `--tools codex`

### Requirement: Update with edit protection
`sancor update` SHALL show a dry-run diff of the installed workflow and adapter files before writing anything. It SHALL keep every file that the project has edited since sancor last wrote it. The edit record is defined by the design decision on update.

#### Scenario: Diff before write
- **WHEN** a user runs `sancor update`
- **THEN** the command SHALL print the changes and SHALL write nothing unless the user confirms

#### Scenario: Project edit is kept
- **WHEN** a project has edited an installed file and a newer sancor has a different template for it
- **THEN** `sancor update` SHALL leave that file unchanged and report it as kept

### Requirement: Environment check
`sancor doctor` SHALL report the version of git, Python, `openspec`, each harness CLI (`claude`, `opencode`, `codex`, `pi`, `agy`) and `gt`. It SHALL exit non-zero when git, Python 3.10 or newer, or `openspec` is missing. A missing harness CLI or `gt` SHALL be reported without failing the command, because `gt` is optional and a project may use only some harnesses.

#### Scenario: Required tool missing
- **WHEN** `openspec` is not installed
- **THEN** `sancor doctor` SHALL print the missing tool, its install step, and exit non-zero

#### Scenario: Optional tool missing
- **WHEN** `gt` is not installed and all required tools are present
- **THEN** `sancor doctor` SHALL report `gt` as not found and exit zero

### Requirement: Version reporting
`sancor --version` SHALL print the sancor version and the bundled workflow version, and SHALL work from any directory, including one that is not a git project.

#### Scenario: Run outside a project
- **WHEN** a user runs `sancor --version` in a directory that is not a git repository
- **THEN** the command SHALL print both versions and exit zero
