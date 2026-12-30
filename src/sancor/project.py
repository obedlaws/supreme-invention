"""Project root discovery, tool lookup and workflow script execution."""

from pathlib import Path
import shutil
import subprocess
import sys

from sancor.assets import assets_root


class SancorError(Exception):
    """A user-facing failure. The message names the next step."""


def project_root(start):
    start = Path(start).resolve()
    if shutil.which("git") is None:
        raise SancorError("git is not installed. Install git, then run `sancor doctor`.")
    result = subprocess.run(
        ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise SancorError(
            f"Not inside a git repository: {start}. Run `git init` in the project, then retry."
        )
    return Path(result.stdout.strip())


def require_tool(name, next_step):
    if shutil.which(name) is None:
        raise SancorError(f"`{name}` was not found on PATH. {next_step}")


def run_workflow_script(name, args, cwd, capture=False):
    """Run a bundled workflow/*.py script with the project root as the working directory."""
    script = assets_root() / "workflow" / name
    return subprocess.run(
        [sys.executable, str(script), *args], cwd=str(cwd),
        capture_output=capture, text=True,
    )
