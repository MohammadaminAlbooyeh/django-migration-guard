"""Command-line interface. Exit codes: 0 clean, 1 findings at ``fail_on``, 2 tool failure."""

import argparse
import sys
import traceback

from django_migration_guard import __version__
from django_migration_guard.config import load_config
from django_migration_guard.git import changed_migration_files
from django_migration_guard.models import Severity
from django_migration_guard.reporters.console import render_console
from django_migration_guard.reporters.github import post_comment


def build_parser():
    parser = argparse.ArgumentParser(prog="django-migration-guard")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check the migrations added since --base")
    check.add_argument("--base", default="origin/main", help="default: %(default)s")
    check.add_argument("--settings", required=True, help="Django settings module")
    check.add_argument(
        "--github-comment", action="store_true", help="post the result on the pull request"
    )
    check.add_argument("--traceback", action="store_true", help="show the traceback of a failure")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        config = load_config()
        files = changed_migration_files(args.base)
        findings, checked, unmatched = [], 0, []
        if files:
            # Imported here so that a change without migrations never loads the project.
            from django_migration_guard.loader import load_migrations

            loader, migrations, unmatched = load_migrations(files, args.settings)

            from django_migration_guard.analyzer import analyze

            findings = analyze(loader, migrations, config)
            checked = len(migrations)
    except Exception as exc:
        if args.traceback:
            traceback.print_exc()
        print(f"django-migration-guard: tool failure: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    render_console(findings, checked, unmatched)
    if args.github_comment:
        post_comment(findings, checked, unmatched)

    threshold = Severity.ERROR if config.fail_on == "error" else Severity.WARNING
    return 1 if any(f.severity >= threshold for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
