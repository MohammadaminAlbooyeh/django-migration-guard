"""Rule registry."""

from django_migration_guard.rules.base import Rule
from django_migration_guard.rules.indexes import AddIndexRule
from django_migration_guard.rules.destructive import RemoveFieldRule, DeleteModelRule, RenameFieldRule, RenameModelRule
from django_migration_guard.rules.columns import AlterFieldRule, NotNullFieldRule
from django_migration_guard.rules.constraints import AddConstraintRule
from django_migration_guard.rules.data import RunPythonRule, RunSQLRule

REGISTRY = [
    AddIndexRule(),
    RemoveFieldRule(),
    DeleteModelRule(),
    RenameFieldRule(),
    RenameModelRule(),
    AlterFieldRule(),
    NotNullFieldRule(),
    AddConstraintRule(),
    RunPythonRule(),
    RunSQLRule(),
]
