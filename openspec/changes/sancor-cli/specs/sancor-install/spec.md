## ADDED Requirements

### Requirement: Installer prerequisites
The Linux installer SHALL check for `git` and Python 3.10 or newer before it writes anything, and SHALL stop with a message naming the missing tool when either is absent.

#### Scenario: Python too old
- **WHEN** `python3` is older than 3.10
- **THEN** the installer SHALL exit non-zero and write no file

### Requirement: Installation
The installer SHALL create a private virtualenv under `~/.local/share/sancor`, install the sancor package into it, and link `sancor` into `~/.local/bin`. When `~/.local/bin` is not on `PATH`, it SHALL print a warning.

#### Scenario: Clean container
- **WHEN** the installer runs on a clean Linux container with git and Python 3.10 or newer
- **THEN** `sancor --version` SHALL run from a directory that is not this repository

#### Scenario: PATH warning
- **WHEN** `~/.local/bin` is not on `PATH`
- **THEN** the installer SHALL print a warning and still complete

### Requirement: Checksum verification
The installer SHALL download the package and verify its SHA-256 against the checksum published next to the script. A mismatch SHALL stop the installer before anything is installed.

#### Scenario: Checksum mismatch
- **WHEN** the downloaded package does not match the published checksum
- **THEN** the installer SHALL exit non-zero and leave no virtualenv or link

### Requirement: Version pinning and upgrade
The installer SHALL accept `--version <tag>` to pin a release. Re-running it SHALL upgrade the existing installation in place. Until a release tag exists, it SHALL install from `main`.

#### Scenario: Re-run upgrades
- **WHEN** a user runs the installer on a machine with sancor already installed
- **THEN** the installation SHALL be replaced with the requested version and the link SHALL remain

### Requirement: Uninstall
`--uninstall` SHALL remove the virtualenv and the `sancor` link and nothing else. It SHALL NOT modify any project.

#### Scenario: Uninstall leaves projects alone
- **WHEN** a user runs the installer with `--uninstall` in a project that has sancor files
- **THEN** the virtualenv and link SHALL be removed and the project files SHALL be unchanged
