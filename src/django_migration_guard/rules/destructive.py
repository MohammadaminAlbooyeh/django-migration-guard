"""DMG002 and DMG003: changes that break code still running during a rolling deploy."""

from django.db.migrations.operations import DeleteModel, RemoveField, RenameField, RenameModel

from django_migration_guard.rules.base import Rule

DROP_LATER = (
    "Stop using it in code first and drop it in a later release "
    "(SeparateDatabaseAndState can remove it from Django's state only); "
    "silence that later migration with # dmg: ignore DMG002"
)
ADD_COPY_REMOVE = "Add the new one, copy the data, switch the code, then remove the old one"


class RemoveRule(Rule):
    rule_id = "DMG002"

    def check(self, operation, context):
        if isinstance(operation, RemoveField):
            if context.has_existing_table(operation.model_name):
                return self.finding(
                    f"RemoveField drops {operation.model_name}.{operation.name}", DROP_LATER
                )
        elif isinstance(operation, DeleteModel):
            if context.has_existing_table(operation.name):
                return self.finding(f"DeleteModel drops the table of {operation.name}", DROP_LATER)
        return None


class RenameRule(Rule):
    rule_id = "DMG003"

    def check(self, operation, context):
        if isinstance(operation, RenameModel):
            # An explicit db_table keeps the table name.
            if context.has_existing_table(operation.old_name) and not context.options(
                operation.old_name
            ).get("db_table"):
                return self.finding(
                    f"RenameModel renames {operation.old_name} to {operation.new_name}",
                    f"{ADD_COPY_REMOVE}, or keep the table name with Meta.db_table",
                )
        elif isinstance(operation, RenameField):
            if context.has_existing_table(operation.model_name) and self._renames_in_database(
                operation, context
            ):
                return self.finding(
                    f"RenameField renames {operation.model_name}."
                    f"{operation.old_name} to {operation.new_name}",
                    f"{ADD_COPY_REMOVE}, or keep the column name with db_column",
                )
        return None

    def _renames_in_database(self, operation, context):
        model = operation.model_name
        old = context.field(context.state_before, model, operation.old_name)
        new = context.field(context.state_after, model, operation.new_name)
        if old.many_to_many:
            return old.m2m_db_table() != new.m2m_db_table()
        return old.column != new.column
