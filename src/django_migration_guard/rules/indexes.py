"""DMG001: indexes built while blocking writes."""

from django.db.migrations.operations import AddIndex

from django_migration_guard.rules.base import Rule


class AddIndexRule(Rule):
    rule_id = "DMG001"

    def check(self, operation, context):
        if not isinstance(operation, AddIndex):
            return None
        if not context.has_existing_table(operation.model_name):
            return None
        # Matched by name: importing django.contrib.postgres requires psycopg.
        concurrent = any(c.__name__ == "AddIndexConcurrently" for c in type(operation).__mro__)
        if not concurrent:
            return self.finding(
                f"AddIndex on {operation.model_name} blocks writes while the index is built",
                "Use AddIndexConcurrently (django.contrib.postgres.operations) "
                "and set atomic = False on the migration",
            )
        if context.migration.atomic:
            return self.finding(
                f"AddIndexConcurrently on {operation.model_name} fails inside a transaction",
                "Set atomic = False on the migration",
            )
        return None
