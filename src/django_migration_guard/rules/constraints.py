from django.db.migrations.operations.models import AddConstraint
from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Rule


class AddConstraintRule(Rule):
    rule_id = "DMG006"

    def check(self, migration, operation):
        if isinstance(operation, AddConstraint):
            return Finding(
                rule_id=self.rule_id,
                message="AddConstraint on an existing table",
                severity=Severity.WARNING,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="Add as NOT VALID, validate separately, or build the unique index concurrently",
            )
        return None
