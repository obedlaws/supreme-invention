#!/usr/bin/env python3
"""Check that an OpenSpec plan lists its external prerequisites before approval.

This is a structural check. It confirms the `## Prerequisites` table is present and
complete, and flags a `none` entry when the tasks mention external dependencies.
The plan reviewer still judges whether the listed prerequisites are correct.
"""

import argparse
from pathlib import Path
import re
import sys


COLUMNS = ["Prerequisite", "Type", "Needed by", "Owner", "Supply step", "Status"]
TYPES = {"access", "credential", "environment", "permission", "human decision"}
STATUSES = {"confirmed", "open"}
DEPENDENCY_PATTERN = re.compile(
    r"\b(runners?|sign[- ]?in|log[- ]?in|credentials?|api[- ]keys?|tokens?|secrets?|"
    r"permissions?|environments?|staging|sandbox|access|accounts?|subscriptions?|quotas?)\b",
    re.IGNORECASE,
)


def section(text, heading):
    """Return the body of a level-2 section, or None when it is absent."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip().lower() == f"## {heading}".lower():
            start = index + 1
            break
    if start is None:
        return None
    body = []
    for line in lines[start:]:
        if re.match(r"^##\s", line):
            break
        body.append(line)
    return body


def table_rows(body):
    """Split the markdown table into a header and data rows of cell values."""
    rows = []
    for line in body:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)
    if not rows:
        return None, []
    return rows[0], rows[1:]


def check(plan_dir):
    errors = []
    proposal = plan_dir / "proposal.md"
    tasks = plan_dir / "tasks.md"
    if not proposal.is_file():
        return [f"Missing {proposal}."]
    text = proposal.read_text(encoding="utf-8")
    body = section(text, "Prerequisites")
    if body is None:
        return ["proposal.md has no `## Prerequisites` section."]

    header, rows = table_rows(body)
    if header != COLUMNS:
        return [f"Prerequisites table must have the columns: {', '.join(COLUMNS)}."]
    if not rows:
        return ["Prerequisites table has no rows. Write `none` if there are no dependencies."]

    only_none = len(rows) == 1 and rows[0][0].lower() == "none"
    if only_none:
        if tasks.is_file() and DEPENDENCY_PATTERN.search(tasks.read_text(encoding="utf-8")):
            matches = sorted({m.group(0).lower() for m in DEPENDENCY_PATTERN.finditer(
                tasks.read_text(encoding="utf-8"))})
            errors.append(
                "Prerequisites lists `none`, but tasks.md mentions external dependencies: "
                f"{', '.join(matches)}. List each one or confirm it is internal."
            )
        return errors

    for number, row in enumerate(rows, start=1):
        if len(row) != len(COLUMNS):
            errors.append(f"Prerequisite row {number} has {len(row)} cells; expected {len(COLUMNS)}.")
            continue
        fields = dict(zip(COLUMNS, row))
        name = fields["Prerequisite"] or f"row {number}"
        for column in ("Prerequisite", "Needed by", "Owner", "Supply step"):
            if not fields[column]:
                errors.append(f"{name}: `{column}` is empty.")
        if fields["Type"].lower() not in TYPES:
            errors.append(f"{name}: Type must be one of {', '.join(sorted(TYPES))}.")
        if fields["Status"].lower() not in STATUSES:
            errors.append(f"{name}: Status must be `confirmed` or `open`.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("change_id")
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="Project root containing openspec/changes (default: current directory)")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.change_id):
        print("Blocked: Expected a kebab-case OpenSpec change ID.", file=sys.stderr)
        return 1
    plan_dir = args.root / "openspec" / "changes" / args.change_id
    errors = check(plan_dir)
    if errors:
        for error in errors:
            print(f"Blocked: {error}", file=sys.stderr)
        return 1
    print(f"Prerequisites listed for {args.change_id}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
