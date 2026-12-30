#!/usr/bin/env python3
"""Copy shared workflow files and selected harness templates into a project.

This is a thin wrapper over the sancor package, which holds the install logic.
"""

import argparse
from pathlib import Path
import sys


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE / "src"))

from sancor.assets import HARNESSES  # noqa: E402
from sancor.install import install  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("harness", choices=(*HARNESSES, "all"), nargs="+")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--keep", metavar="PATH", action="append", default=[],
                        help="Use the existing file at this project-relative template path")
    args = parser.parse_args()
    harnesses = HARNESSES if "all" in args.harness else dict.fromkeys(args.harness)
    try:
        install(args.project.resolve(), harnesses, args.dry_run, set(args.keep), source=SOURCE)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
