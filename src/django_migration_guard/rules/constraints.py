from __future__ import annotations

from typing import Iterable

from django.db.migrations.operations import AddConstraint

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule, RuleMatch


class DMG006AddConstraint(Rule):
    id = "DMG006"
    severity = Severity.WARNING
    safer_approach = (
        "Add as NOT VALID, validate separately, or build the unique index concurrently"
    )

    def check(self, operation: AddConstraint, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, AddConstraint):
            yield RuleMatch(
                rule_id=self.id,
                severity=self.severity,
                message=f"AddConstraint {operation.constraint.name} on an existing table may lock writes.",
                safer_approach=self.safer_approach,
                migration=migration,
                operation="AddConstraint",
            )
