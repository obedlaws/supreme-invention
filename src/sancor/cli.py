"""The `sancor` command line."""

import argparse
import subprocess
import sys

from sancor import __version__, manifest, plan, update
from sancor.assets import HARNESSES, workflow_version
from sancor.doctor import run_doctor
from sancor.install import collect_files, install
from sancor.project import SancorError, project_root, require_tool


OPENSPEC_TOOLS = {
    "claude-code": "claude",
    "opencode": "opencode",
    "codex": "codex",
    "pi": "pi",
    "antigravity": "antigravity-cli",
}


def selected_harnesses(values):
    if not values or "all" in values:
        return list(HARNESSES)
    return list(dict.fromkeys(values))


def openspec_command(root, harnesses):
    if (root / "openspec").is_dir():
        return ["openspec", "update", str(root)]
    tools = ",".join(OPENSPEC_TOOLS[harness] for harness in harnesses)
    return ["openspec", "init", "--profile", "core", "--scope", "project",
            "--tools", tools, str(root)]


def cmd_init(args):
    root = project_root(args.path)
    harnesses = selected_harnesses(args.harness)
    if not args.dry_run:
        require_tool("openspec", "Install OpenSpec, then run `sancor doctor`.")
    written, _ = install(root, harnesses, args.dry_run, set(args.keep))
    command = openspec_command(root, harnesses)
    if args.dry_run:
        print(f"Would run in {root}: {' '.join(command)}")
        return 0
    record = {}
    for name in written:
        record[name] = manifest.file_digest(root / name)
    existing = manifest.load(root) or {}
    existing_files = dict(existing.get("files", {}))
    existing_files.update(record)
    manifest.save(root, sorted(set(existing.get("harnesses", [])) | set(harnesses)),
                  existing_files)
    result = subprocess.run(command, cwd=str(root))
    if result.returncode != 0:
        raise SancorError(f"`{' '.join(command)}` failed; the workflow files were written. "
                          "Fix the OpenSpec error and re-run `sancor init`.")
    return 0


def cmd_update(args):
    root = project_root(args.path)
    record = update.check_recorded(root)
    harnesses = record.get("harnesses") or list(HARNESSES)
    current = update.plan_update(root, harnesses)
    update.report(current, print)
    if args.dry_run:
        return 0
    if not update.confirm(current, args.yes):
        print("No changes written.")
        return 0
    count = update.apply(root, harnesses, current)
    print(f"Updated {count} file(s).")
    return 0


def cmd_validate(args):
    root = project_root(args.path)
    lines, passed = plan.validate(root, args.change_id)
    print("\n\n".join(lines))
    print("\nValidation passed." if passed else "\nValidation failed.")
    return 0 if passed else 1


def cmd_approve(args):
    root = project_root(args.path)
    return plan.approve(root, args.change_id, args.by)


def cmd_check(args):
    root = project_root(args.path)
    return plan.check(root, args.change_id)


def cmd_doctor(args):
    return 1 if run_doctor() else 0


def build_parser():
    parser = argparse.ArgumentParser(prog="sancor", description="Set up and drive the simple-aisdlc workflow.")
    parser.add_argument("--version", action="version",
                        version=f"sancor {__version__} (workflow {workflow_version()})")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Install the workflow into a project")
    init.add_argument("path", nargs="?", default=".")
    init.add_argument("--harness", action="append", choices=(*HARNESSES, "all"), default=None,
                      help="Harness adapter to install (repeatable; default all)")
    init.add_argument("--dry-run", action="store_true")
    init.add_argument("--keep", metavar="PATH", action="append", default=[],
                      help="Use the existing file at this project-relative template path")
    init.set_defaults(func=cmd_init)

    upd = commands.add_parser("update", help="Refresh installed workflow files")
    upd.add_argument("path", nargs="?", default=".")
    upd.add_argument("--dry-run", action="store_true", help="Show changes and write nothing")
    upd.add_argument("--yes", action="store_true", help="Apply without asking")
    upd.set_defaults(func=cmd_update)

    val = commands.add_parser("validate", help="Validate a plan at its committed revision")
    val.add_argument("change_id")
    val.add_argument("path", nargs="?", default=".")
    val.set_defaults(func=cmd_validate)

    appr = commands.add_parser("approve", help="Record approval of a committed plan")
    appr.add_argument("change_id")
    appr.add_argument("--by", help="Approver name (defaults to git user.name)")
    appr.add_argument("path", nargs="?", default=".")
    appr.set_defaults(func=cmd_approve)

    chk = commands.add_parser("check", help="Run the apply gate for a change")
    chk.add_argument("change_id")
    chk.add_argument("path", nargs="?", default=".")
    chk.set_defaults(func=cmd_check)

    doc = commands.add_parser("doctor", help="Check the tools the workflow needs")
    doc.set_defaults(func=cmd_doctor)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (SancorError, OSError, ValueError) as error:
        print(f"sancor: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
