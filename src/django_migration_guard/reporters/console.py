"""Terminal output."""

from django_migration_guard.models import Severity


def render_console(findings, checked, unmatched):
    for name in unmatched:
        print(f"warning: not checked, no installed app loads it: {name}")
    for finding in findings:
        location = f"{finding.path}:{finding.line}" if finding.line else finding.path
        print(f"{location}: {finding.rule_id} {finding.severity.name.lower()}: {finding.message}")
        print(f"    safer: {finding.safer}")

    errors = sum(f.severity == Severity.ERROR for f in findings)
    print(
        f"Checked {checked} migration(s): {errors} error(s), {len(findings) - errors} warning(s)."
    )
