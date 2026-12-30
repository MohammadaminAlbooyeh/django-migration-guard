"""DMG004 and DMG005: column changes."""

from django.db.migrations.operations import AddField, AlterField
from django.db.models import NOT_PROVIDED

from django_migration_guard.rules.base import Rule

# Django internal types that share a PostgreSQL column type.
SAME_TYPE = {
    "AutoField": "IntegerField",
    "BigAutoField": "BigIntegerField",
    "SmallAutoField": "SmallIntegerField",
    "PositiveIntegerField": "IntegerField",
    "PositiveBigIntegerField": "BigIntegerField",
    "PositiveSmallIntegerField": "SmallIntegerField",
    "SlugField": "CharField",
    "FileField": "CharField",
    "FilePathField": "CharField",
}


def column_type(field):
    """A comparable (type, *parameters) description of the column behind ``field``."""
    if field.is_relation:
        return column_type(field.target_field)
    if type(field).__name__ == "ArrayField":
        return ("Array", column_type(field.base_field))

    custom = next(c for c in type(field).__mro__ if "db_type" in vars(c))
    if not custom.__module__.startswith("django."):
        from django.db import connection

        return ("custom", field.db_type(connection))

    kind = field.get_internal_type()
    kind = SAME_TYPE.get(kind, kind)
    if kind == "CharField":
        return (kind, field.max_length, getattr(field, "db_collation", None))
    if kind == "TextField":
        return (kind, getattr(field, "db_collation", None))
    if kind == "DecimalField":
        return (kind, field.max_digits, field.decimal_places)
    return (kind,)


def rewrites_column(old, new):
    """Whether PostgreSQL has to rewrite or rescan the table to go from ``old`` to ``new``."""
    if old == new:
        return False
    # Widening a varchar, or turning it into text, only changes the catalog.
    if old[0] == "CharField" and new[0] == "CharField" and old[2] == new[2]:
        return new[1] is not None and (old[1] is None or new[1] < old[1])
    if old[0] == "CharField" and new[0] == "TextField":
        return old[2] != new[1]
    # So does raising numeric precision while keeping the scale.
    if old[0] == new[0] == "DecimalField":
        return old[2] != new[2] or new[1] < old[1]
    return True


class AlterColumnTypeRule(Rule):
    rule_id = "DMG004"

    def check(self, operation, context):
        if not isinstance(operation, AlterField):
            return None
        model = operation.model_name
        if not context.has_existing_table(model):
            return None
        old = context.field(context.state_before, model, operation.name)
        new = context.field(context.state_after, model, operation.name)
        if old.many_to_many or new.many_to_many:
            return None
        if not rewrites_column(column_type(old), column_type(new)):
            return None
        return self.finding(
            f"AlterField changes the column type of {model}.{operation.name}",
            "Add a new column, backfill it, switch the code, then drop the old column",
        )


class NotNullFieldRule(Rule):
    rule_id = "DMG005"

    def check(self, operation, context):
        if not isinstance(operation, AddField):
            return None
        field = operation.field
        if field.many_to_many or field.null or getattr(field, "generated", False):
            return None
        if getattr(field, "db_default", NOT_PROVIDED) is not NOT_PROVIDED:
            return None
        if not context.has_existing_table(operation.model_name):
            return None
        return self.finding(
            f"New NOT NULL field {operation.model_name}.{operation.name} has no db_default, "
            "so inserts from the old code fail",
            "Add db_default (Django 5.0+), or add the field with null=True first",
        )
