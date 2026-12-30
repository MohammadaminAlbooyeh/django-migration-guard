"""DMG006: constraints validated while the table is locked."""

from django.db.migrations.operations import AddConstraint

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule


class AddConstraintRule(Rule):
    rule_id = "DMG006"
    severity = Severity.WARNING

    def check(self, operation, context):
        if not isinstance(operation, AddConstraint):
            return None
        # Matched by name: importing django.contrib.postgres requires psycopg.
        if any(c.__name__ == "AddConstraintNotValid" for c in type(operation).__mro__):
            return None
        if not context.has_existing_table(operation.model_name):
            return None
        return self.finding(
            f"AddConstraint on {operation.model_name} locks the table while it is checked",
            "For a check constraint use AddConstraintNotValid, then ValidateConstraint in a "
            "later migration; for a unique constraint build the index concurrently first",
        )
