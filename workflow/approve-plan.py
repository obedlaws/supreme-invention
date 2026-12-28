#!/usr/bin/env python3
"""Record the human approval for the current, reviewed OpenSpec plan commit."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


def run(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("change_id")
    parser.add_argument("--by", help="Approver name (defaults to git user.name)")
    args = parser.parse_args()
    try:
        root = Path(run(Path.cwd(), "rev-parse", "--show-toplevel"))
        revision = run(root, "rev-parse", "HEAD")
        approver = args.by or run(root, "config", "user.name")
        plan = root / "openspec" / "changes" / args.change_id
        if not plan.is_dir():
            raise ValueError(f"OpenSpec change not found: {args.change_id}")
        if run(root, "status", "--porcelain", "--", str(plan.relative_to(root))):
            raise ValueError("Commit the reviewed plan before approving it.")
        approval = {"decision": "approved", "change_id": args.change_id,
                    "plan_revision": revision, "approved_by": approver}
        destination = root / "docs" / "handoff" / "approvals" / f"{args.change_id}.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(approval, indent=2) + "\n", encoding="utf-8")
        temporary.replace(destination)
        print(f"Approved {args.change_id} at {revision}; record: {destination.relative_to(root)}")
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Cannot approve plan: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
