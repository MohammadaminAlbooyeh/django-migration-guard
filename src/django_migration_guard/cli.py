"""Command line interface. Exit codes: 0 clean, 1 findings, 2 tool failure."""

from __future__ import annotations

import argparse
import os
import sys

import django

from django_migration_guard import __version__
from django_migration_guard.analyzer import AnalysisResult, analyze
from django_migration_guard.config import load_config
from django_migration_guard.git import changed_files
from django_migration_guard.reporters import console, github
from django_migration_guard.rules import ALL_RULE_IDS


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="django-migration-guard")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Check migrations changed since --base")
    check.add_argument("--base", default="origin/main", help="Base ref to diff against")
    check.add_argument(
        "--settings",
        help="Django settings module (default: $DJANGO_SETTINGS_MODULE)",
    )
    check.add_argument(
        "--ignore-rule",
        action="append",
        default=[],
        choices=sorted(ALL_RULE_IDS),
        help="Rule id to ignore (repeatable)",
    )
    check.add_argument(
        "--exclude-app",
        action="append",
        default=[],
        help="App label to exclude (repeatable)",
    )
    check.add_argument(
        "--fail-on",
        choices=["error", "warning"],
        help="Lowest severity that fails the run (default: error)",
    )
    check.add_argument(
        "--github-comment",
        action="store_true",
        help="Post the findings as a pull request comment (needs GITHUB_TOKEN)",
    )
    return parser


def _run(args: argparse.Namespace) -> AnalysisResult:
    files = changed_files(args.base)
    if not files:
        return AnalysisResult([])

    if args.settings:
        os.environ["DJANGO_SETTINGS_MODULE"] = args.settings
    if not os.environ.get("DJANGO_SETTINGS_MODULE"):
        raise ValueError("pass --settings or set DJANGO_SETTINGS_MODULE")
    # A console script does not have the project directory on sys.path.
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    django.setup()

    # Imported late so that nothing touches Django before it is configured.
    from django_migration_guard.loader import load_changed_migrations

    config = load_config()
    return analyze(
        load_changed_migrations(files),
        ignore_ids={*config.get("ignore_rules", []), *args.ignore_rule},
        exclude_apps={*config.get("exclude_apps", []), *args.exclude_app},
    )


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        result = _run(args)
        fail_on = args.fail_on or load_config().get("fail_on", "error")
    except Exception as exc:
        print(
            f"django-migration-guard: tool failure: {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return 2

    console.report(result)
    if args.github_comment:
        github.report(result)
    failing = result.error_count
    if fail_on == "warning":
        failing += result.warning_count
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
