from __future__ import annotations

from collections.abc import Iterable

from django.db.migrations.operations import AddConstraint

from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Context, Rule
from django_migration_guard.rules.indexes import is_named


class DMG006AddConstraint(Rule):
    id = "DMG006"
    severity = Severity.WARNING
    safer_approach = (
        "Add as NOT VALID, validate separately, or build the unique index concurrently"
    )

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if not isinstance(operation, AddConstraint):
            return
        if is_named(operation, "AddConstraintNotValid"):
            return
        yield self.finding(
            operation,
            context,
            f"AddConstraint {operation.constraint.name} on {operation.model_name} "
            "locks the table while existing rows are checked.",
        )
