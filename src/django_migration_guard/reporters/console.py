"""Console reporter."""

from django_migration_guard.models import Severity


def render_console(findings):
    if not findings:
        print("No findings.")
        return
    for f in findings:
        print(f"[{f.rule_id}] {f.severity.name}: {f.message} ({f.migration})")
        print(f"  safer: {f.safer}")
