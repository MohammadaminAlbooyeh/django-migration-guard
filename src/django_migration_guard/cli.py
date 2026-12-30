from __future__ import annotations

import argparse
import os
import sys

import django

from django_migration_guard.analyzer import analyze
from django_migration_guard.config import load_config
from django_migration_guard.git import changed_migrations
from django_migration_guard.loader import load_changed_migrations
from django_migration_guard.reporters.console import ConsoleReporter


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="django-migration-guard")
    parser.add_argument(
        "--base", default="origin/main", help="Base branch to diff against"
    )
    parser.add_argument(
        "--settings",
        required=True,
        help="Django settings module (e.g. mysite.settings)",
    )
    parser.add_argument(
        "--ignore-rule", action="append", default=[], help="Rule id to ignore"
    )
    parser.add_argument(
        "--exclude-app", action="append", default=[], help="App label to exclude"
    )
    parser.add_argument(
        "--fail-on",
        choices=["error", "warning"],
        default="error",
        help="Fail on errors only or on warnings too",
    )
    args = parser.parse_args(argv)

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", args.settings)
    try:
        django.setup()
    except Exception as exc:  # pragma: no cover - tool failure
        print(
            f"django-migration-guard: failed to load Django settings: {exc}",
            file=sys.stderr,
        )
        return 2

    try:
        config = load_config()
        ignore_rules = set(config.get("ignore_rules", [])) | set(args.ignore_rule)
        exclude_apps = set(config.get("exclude_apps", [])) | set(args.exclude_app)
        fail_on = config.get("fail_on", args.fail_on)

        changes = changed_migrations(args.base)
        if not changes:
            return ConsoleReporter().report([], 0, 0, fail_on=fail_on)

        migrations = load_changed_migrations(changes)
        result = analyze(
            migrations,
            ignore_ids=ignore_rules,
            exclude_apps=exclude_apps,
        )
        return ConsoleReporter().report(
            result.findings, result.error_count, result.warning_count, fail_on=fail_on
        )
    except Exception as exc:  # pragma: no cover - tool failure
        print(f"django-migration-guard: tool failure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
