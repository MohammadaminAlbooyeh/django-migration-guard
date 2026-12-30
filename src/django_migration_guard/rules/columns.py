from __future__ import annotations

from typing import Iterable

from django.db.migrations.operations.fields import AddField, AlterField

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule, RuleMatch


class DMG004AlterFieldTypeChange(Rule):
    id = "DMG004"
    severity = Severity.ERROR
    safer_approach = (
        "Add a new column, backfill data, switch code, then remove the old column"
    )

    def check(self, operation: AlterField, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, AlterField):
            yield RuleMatch(
                rule_id=self.id,
                severity=self.severity,
                message=f"AlterField on {operation.model_name}.{operation.name} may change the column type.",
                safer_approach=self.safer_approach,
                migration=migration,
                operation="AlterField",
            )


class DMG005NotNullWithoutDefault(Rule):
    id = "DMG005"
    severity = Severity.ERROR
    safer_approach = "Add db_default or make the field nullable first"

    def check(self, operation: AddField, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, AddField):
            field = operation.field
            if (
                not getattr(field, "null", True)
                and getattr(field, "db_default", None) is None
            ):
                yield RuleMatch(
                    rule_id=self.id,
                    severity=self.severity,
                    message=f"AddField {operation.model_name}.{operation.name} is NOT NULL without a database default.",
                    safer_approach=self.safer_approach,
                    migration=migration,
                    operation="AddField",
                )
