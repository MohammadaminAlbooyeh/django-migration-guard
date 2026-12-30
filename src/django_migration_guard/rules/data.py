from __future__ import annotations

from typing import Iterable

from django.db.migrations.operations.special import RunPython, RunSQL

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule, RuleMatch


class DMG007DataMigrationWithoutReverse(Rule):
    id = "DMG007"
    severity = Severity.WARNING
    safer_approach = "Provide reverse code"

    def check(self, operation, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, (RunPython, RunSQL)):
            reverse_code = getattr(operation, "reverse_code", None)
            reverse_sql = getattr(operation, "reverse_sql", None)
            if not reverse_code and not reverse_sql:
                yield RuleMatch(
                    rule_id=self.id,
                    severity=self.severity,
                    message=f"{operation.__class__.__name__} has no reverse code; the migration cannot be rolled back.",
                    safer_approach=self.safer_approach,
                    migration=migration,
                    operation=operation.__class__.__name__,
                )
