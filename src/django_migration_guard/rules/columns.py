from django.db.migrations.operations.fields import AlterField
from django.db.models import NOT_PROVIDED
from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Rule


class AlterFieldRule(Rule):
    rule_id = "DMG004"

    def check(self, migration, operation):
        if isinstance(operation, AlterField):
            # Best-effort: flag any AlterField as type change candidate
            return Finding(
                rule_id=self.rule_id,
                message="AlterField that changes the column type",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="New column plus backfill",
            )
        return None


class NotNullFieldRule(Rule):
    rule_id = "DMG005"

    def check(self, migration, operation):
        from django.db.migrations.operations.fields import AddField

        if isinstance(operation, AddField):
            field = getattr(operation, "field", None)
            if field is not None and not getattr(field, "null", False):
                db_default = getattr(field, "db_default", NOT_PROVIDED)
                if db_default is NOT_PROVIDED:
                    return Finding(
                        rule_id=self.rule_id,
                        message="New NOT NULL field without db_default",
                        severity=Severity.ERROR,
                        migration=str(migration),
                        operation=operation.__class__.__name__,
                        safer="Add db_default or make it nullable first",
                    )
        return None
