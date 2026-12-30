from django.db.migrations.operations.fields import RemoveField, RenameField
from django.db.migrations.operations.models import DeleteModel, RenameModel
from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules.base import Rule


class RemoveFieldRule(Rule):
    rule_id = "DMG002"

    def check(self, migration, operation):
        if isinstance(operation, RemoveField):
            return Finding(
                rule_id=self.rule_id,
                message="RemoveField",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="Stop using it in code first, drop it in a later release",
            )
        return None


class DeleteModelRule(Rule):
    rule_id = "DMG002"

    def check(self, migration, operation):
        if isinstance(operation, DeleteModel):
            return Finding(
                rule_id=self.rule_id,
                message="DeleteModel",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="Stop using it in code first, drop it in a later release",
            )
        return None


class RenameFieldRule(Rule):
    rule_id = "DMG003"

    def check(self, migration, operation):
        if isinstance(operation, RenameField):
            return Finding(
                rule_id=self.rule_id,
                message="RenameField",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="Add new, copy data, switch code, remove old",
            )
        return None


class RenameModelRule(Rule):
    rule_id = "DMG003"

    def check(self, migration, operation):
        if isinstance(operation, RenameModel):
            return Finding(
                rule_id=self.rule_id,
                message="RenameModel",
                severity=Severity.ERROR,
                migration=str(migration),
                operation=operation.__class__.__name__,
                safer="Add new, copy data, switch code, remove old",
            )
        return None
