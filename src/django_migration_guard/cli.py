"""Command-line interface for django-migration-guard."""

import argparse
import sys

from django_migration_guard.analyzer import analyze
from django_migration_guard.config import load_config
from django_migration_guard.git import changed_migration_files
from django_migration_guard.loader import load_migrations
from django_migration_guard.models import Severity
from django_migration_guard.reporters.console import render_console


def main(argv=None):
    parser = argparse.ArgumentParser(prog="django-migration-guard")
    parser.add_argument("command", choices=["check"])
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--settings", required=True)
    parser.add_argument("--head", default="HEAD")
    args = parser.parse_args(argv)

    if args.command != "check":
        return 2

    try:
        config = load_config()
        files = changed_migration_files(args.base, args.head)
        migrations = load_migrations(files, args.settings)
        findings = analyze(migrations, config)
    except Exception as exc:
        print(f"django-migration-guard: tool failure: {exc}", file=sys.stderr)
        return 2

    render_console(findings)

    fail_on = config.get("fail_on", "error")
    threshold = Severity.ERROR if fail_on == "error" else Severity.WARNING
    has_blocking = any(f.severity >= threshold for f in findings)
    return 1 if has_blocking else 0


if __name__ == "__main__":
    raise SystemExit(main())
