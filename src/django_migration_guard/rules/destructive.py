from __future__ import annotations

from typing import Iterable

from django.db.migrations.operations.fields import RemoveField
from django.db.migrations.operations.models import DeleteModel, RenameField, RenameModel

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule, RuleMatch


class DMG002DestructiveChange(Rule):
    id = "DMG002"
    severity = Severity.ERROR
    safer_approach = "Stop using it in code first, drop it in a later release"

    def check(self, operation, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, (RemoveField, DeleteModel)):
            yield RuleMatch(
                rule_id=self.id,
                severity=self.severity,
                message=f"{operation.__class__.__name__} removes a column/model still possibly in use.",
                safer_approach=self.safer_approach,
                migration=migration,
                operation=operation.__class__.__name__,
            )


class DMG003Rename(Rule):
    id = "DMG003"
    severity = Severity.ERROR
    safer_approach = "Add new, copy data, switch code, remove old"

    def check(self, operation, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, (RenameField, RenameModel)):
            yield RuleMatch(
                rule_id=self.id,
                severity=self.severity,
                message=f"{operation.__class__.__name__} can break old code during a rolling deploy.",
                safer_approach=self.safer_approach,
                migration=migration,
                operation=operation.__class__.__name__,
            )
