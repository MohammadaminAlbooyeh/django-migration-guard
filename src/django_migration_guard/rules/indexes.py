from django.db.migrations.operations.models import AddIndex
from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Rule


class AddIndexRule(Rule):
    rule_id = "DMG001"

    def check(self, migration, operation):
        if isinstance(operation, AddIndex) and not getattr(operation, "concurrently", False):
            return Finding(
                rule_id=self.rule_id,
                message="AddIndex without concurrency",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="AddIndexConcurrently with atomic = False",
            )
        return None
