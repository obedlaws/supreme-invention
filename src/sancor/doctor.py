"""Report the tools the workflow needs, with their versions."""

import shutil
import subprocess
import sys


OPENSPEC_VERIFIED = "2.4.2"

# (command, required, install hint)
TOOLS = [
    ("git", True, "Install Git."),
    ("python3", True, "Install Python 3.10 or newer."),
    ("openspec", True, f"Install OpenSpec (verified with {OPENSPEC_VERIFIED})."),
    ("claude", False, "Needed only for the claude-code harness."),
    ("opencode", False, "Needed only for the opencode harness."),
    ("codex", False, "Needed only for the codex harness."),
    ("pi", False, "Needed only for the pi harness."),
    ("agy", False, "Needed only for the antigravity harness."),
    ("gt", False, "Needed only for Gitea tracker operations (optional)."),
]


def version_of(command):
    try:
        result = subprocess.run(
            [command, "--version"], capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = (result.stdout or result.stderr or "").strip().splitlines()
    return lines[0].strip() if lines else "unknown version"


def python_ok():
    """The interpreter running sancor, and the python3 on PATH, must both be 3.10+."""
    if sys.version_info < (3, 10):
        return False, f"running Python {sys.version.split()[0]}"
    return True, sys.version.split()[0]


def run_doctor(out=print):
    """Print one line per tool and return the number of missing required tools."""
    missing = 0
    for command, required, hint in TOOLS:
        if command == "python3":
            ok, detail = python_ok()
            path_python = shutil.which("python3")
            if ok and path_python is None:
                ok, detail = False, "python3 not on PATH"
            if not ok:
                missing += 1
                out(f"python3: {detail} (required) - {hint}")
            else:
                out(f"python3: {detail}")
            continue
        if shutil.which(command) is None:
            if required:
                missing += 1
                out(f"{command}: NOT FOUND (required) - {hint}")
            else:
                out(f"{command}: not found (optional) - {hint}")
            continue
        out(f"{command}: {version_of(command) or 'found, version unknown'}")
    if missing:
        out(f"{missing} required tool(s) missing.")
    else:
        out("All required tools are present.")
    return missing
