from django.db.migrations.operations.special import RunPython, RunSQL
from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Rule


class RunPythonRule(Rule):
    rule_id = "DMG007"

    def check(self, migration, operation):
        if isinstance(operation, RunPython):
            reverse = getattr(operation, "reverse_code", None)
            if reverse is None:
                return Finding(
                    rule_id=self.rule_id,
                    message="RunPython without a reverse",
                    severity=Severity.WARNING,
                    migration=str(migration),
                    operation=operation.__class__.__name__,
                    safer="Provide reverse code",
                )
        return None


class RunSQLRule(Rule):
    rule_id = "DMG007"

    def check(self, migration, operation):
        if isinstance(operation, RunSQL):
            reverse = getattr(operation, "reverse_sql", None)
            if not reverse:
                return Finding(
                    rule_id=self.rule_id,
                    message="RunSQL without a reverse",
                    severity=Severity.WARNING,
                    migration=str(migration),
                    operation=operation.__class__.__name__,
                    safer="Provide reverse code",
                )
        return None
