"""Rule registry."""

from django_migration_guard.rules.base import Context, Rule
from django_migration_guard.rules.columns import AlterColumnTypeRule, NotNullFieldRule
from django_migration_guard.rules.constraints import AddConstraintRule
from django_migration_guard.rules.data import IrreversibleRule
from django_migration_guard.rules.destructive import RemoveRule, RenameRule
from django_migration_guard.rules.indexes import AddIndexRule

REGISTRY = [
    AddIndexRule(),
    RemoveRule(),
    RenameRule(),
    AlterColumnTypeRule(),
    NotNullFieldRule(),
    AddConstraintRule(),
    IrreversibleRule(),
]

__all__ = ["REGISTRY", "Context", "Rule"]
