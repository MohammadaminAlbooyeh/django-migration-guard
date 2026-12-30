"""DMG007: data migrations that cannot be rolled back."""

from django.db.migrations.operations import RunPython, RunSQL

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule


class IrreversibleRule(Rule):
    rule_id = "DMG007"
    severity = Severity.WARNING

    def check(self, operation, context):
        if isinstance(operation, RunPython) and operation.reverse_code is None:
            return self.finding(
                "RunPython without a reverse",
                "Pass reverse_code (RunPython.noop if there is nothing to undo)",
            )
        # RunSQL.noop is an empty string, so only None means "no reverse".
        if isinstance(operation, RunSQL) and operation.reverse_sql is None:
            return self.finding(
                "RunSQL without a reverse",
                "Pass reverse_sql (RunSQL.noop if there is nothing to undo)",
            )
        return None
