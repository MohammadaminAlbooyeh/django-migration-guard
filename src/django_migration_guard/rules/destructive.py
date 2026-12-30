from __future__ import annotations

from collections.abc import Iterable

from django.db.migrations.operations import (
    DeleteModel,
    RemoveField,
    RenameField,
    RenameModel,
)

from django_migration_guard.models import Finding
from django_migration_guard.rules.base import Context, Rule


class DMG002DestructiveChange(Rule):
    id = "DMG002"
    safer_approach = "Stop using it in code first, drop it in a later release"

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if isinstance(operation, RemoveField):
            what = f"field {operation.model_name}.{operation.name}"
        elif isinstance(operation, DeleteModel):
            what = f"model {operation.name}"
        else:
            return
        yield self.finding(
            operation,
            context,
            f"Removing {what} breaks old code that still uses it, and loses data.",
        )


class DMG003Rename(Rule):
    id = "DMG003"
    safer_approach = "Add new, copy data, switch code, remove old"

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if isinstance(operation, RenameField):
            what = (
                f"field {operation.model_name}.{operation.old_name} "
                f"to {operation.new_name}"
            )
        elif isinstance(operation, RenameModel):
            what = f"model {operation.old_name} to {operation.new_name}"
        else:
            return
        yield self.finding(
            operation,
            context,
            f"Renaming {what} breaks old code during a rolling deploy.",
        )
