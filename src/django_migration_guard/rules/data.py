from __future__ import annotations

from collections.abc import Iterable

from django.db.migrations.operations import RunPython, RunSQL

from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Context, Rule


class DMG007DataMigrationWithoutReverse(Rule):
    id = "DMG007"
    severity = Severity.WARNING
    safer_approach = "Provide reverse code"

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if isinstance(operation, RunPython):
            reverse, hint = operation.reverse_code, "RunPython.noop"
        elif isinstance(operation, RunSQL):
            # An empty string (RunSQL.noop) is a valid reverse.
            reverse, hint = operation.reverse_sql, "RunSQL.noop"
        else:
            return
        if reverse is None:
            yield self.finding(
                operation,
                context,
                f"{type(operation).__name__} has no reverse, "
                "so the migration cannot be rolled back.",
                f"Provide reverse code, or {hint} if there is nothing to undo",
            )
