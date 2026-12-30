from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from django.db.migrations.operations import AddField, AlterField
from django.db.models import NOT_PROVIDED, Field

from django_migration_guard.models import Finding
from django_migration_guard.rules.base import Context, Rule

# PostgreSQL column types that are spelled differently from the internal type.
# Types that are not listed are compared by their internal type name.
_PG_TYPES = {
    "AutoField": "integer",
    "IntegerField": "integer",
    "PositiveIntegerField": "integer",
    "BigAutoField": "bigint",
    "BigIntegerField": "bigint",
    "PositiveBigIntegerField": "bigint",
    "SmallAutoField": "smallint",
    "SmallIntegerField": "smallint",
    "PositiveSmallIntegerField": "smallint",
    "CharField": "varchar",
    "SlugField": "varchar",
    "FileField": "varchar",
    "FilePathField": "varchar",
    "ImageField": "varchar",
    "TextField": "text",
    "DecimalField": "numeric",
}


class _PostgresConnection:
    """Enough of a connection for custom fields that branch on the vendor."""

    vendor = "postgresql"


def column_type(field: Any) -> tuple:
    """Describe the PostgreSQL column of a field resolved in a rendered model."""
    collation = getattr(field, "db_collation", None)
    if field.is_relation:
        # A foreign key column has the type of the column it points to.
        target = column_type(field.target_field)
        serial = {"AutoField", "BigAutoField", "SmallAutoField"}
        return ("serial-ref" if target[0] in serial else target[0], *target[1:])

    if type(field).db_type is not Field.db_type:
        try:
            custom = field.db_type(_PostgresConnection())
        except Exception:
            custom = f"{type(field).__module__}.{type(field).__qualname__}"
        return (custom, None, None, collation)

    internal = field.get_internal_type()
    kind = _PG_TYPES.get(internal, internal)
    if kind == "varchar":
        return (kind, field.max_length, None, collation)
    if kind == "numeric":
        return (kind, field.max_digits, field.decimal_places, collation)
    return (kind, None, None, collation)


def rewrites_column(old: tuple, new: tuple) -> bool:
    """Whether changing `old` into `new` makes PostgreSQL rewrite or re-check rows."""
    if old == new:
        return False
    old_kind, old_size, old_scale, old_collation = old
    new_kind, new_size, new_scale, new_collation = new
    if old_collation != new_collation:
        return True
    if old_kind == "varchar" and new_kind == "text":
        return False
    if old_kind != new_kind:
        return True
    if old_kind == "varchar":
        return new_size is not None and (old_size is None or new_size < old_size)
    if old_kind == "numeric" and old_scale == new_scale:
        return new_size is not None and (old_size is None or new_size < old_size)
    return True


def _normalise(kind: tuple) -> tuple:
    # A foreign key to an AutoField is stored as a plain integer.
    if kind[0] == "serial-ref":
        return ("integer", *kind[1:])
    return kind


class DMG004AlterFieldTypeChange(Rule):
    id = "DMG004"
    safer_approach = (
        "Add a new column, backfill data, switch code, then remove the old column"
    )

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if not isinstance(operation, AlterField) or context.state is None:
            return
        app, model, name = (
            context.app_label,
            operation.model_name_lower,
            operation.name,
        )
        after = context.state.clone()
        old_field = context.state.apps.get_model(app, model)._meta.get_field(name)
        operation.state_forwards(app, after)
        new_field = after.apps.get_model(app, model)._meta.get_field(name)
        if old_field.many_to_many or new_field.many_to_many:
            return
        old = _normalise(column_type(old_field))
        new = _normalise(column_type(new_field))
        if rewrites_column(old, new):
            yield self.finding(
                operation,
                context,
                f"AlterField on {operation.model_name}.{name} changes the column "
                f"type from {_describe(old)} to {_describe(new)}.",
            )


def _describe(kind: tuple) -> str:
    name, size, scale, collation = kind
    sizes = ",".join(str(v) for v in (size, scale) if v is not None)
    text = f"{name}({sizes})" if sizes else str(name)
    return f"{text} collate {collation}" if collation else text


class DMG005NotNullWithoutDefault(Rule):
    id = "DMG005"
    safer_approach = "Add db_default or make the field nullable first"

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if not isinstance(operation, AddField):
            return
        field: Any = operation.field
        # Many-to-many fields add no column; generated columns take no default.
        if field.many_to_many or getattr(field, "generated", False):
            return
        # db_default only exists from Django 5.0.
        if field.null or getattr(field, "db_default", NOT_PROVIDED) is not NOT_PROVIDED:
            return
        yield self.finding(
            operation,
            context,
            f"New field {operation.model_name}.{operation.name} is NOT NULL "
            "without a database default, so inserts from old code fail.",
        )
