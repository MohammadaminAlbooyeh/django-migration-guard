"""Rule registry."""

from __future__ import annotations

from collections.abc import Iterable

from .base import Context, Rule
from .columns import DMG004AlterFieldTypeChange, DMG005NotNullWithoutDefault
from .constraints import DMG006AddConstraint
from .data import DMG007DataMigrationWithoutReverse
from .destructive import DMG002DestructiveChange, DMG003Rename
from .indexes import DMG001AddIndexConcurrently

ALL_RULES: list[type[Rule]] = [
    DMG001AddIndexConcurrently,
    DMG002DestructiveChange,
    DMG003Rename,
    DMG004AlterFieldTypeChange,
    DMG005NotNullWithoutDefault,
    DMG006AddConstraint,
    DMG007DataMigrationWithoutReverse,
]

ALL_RULE_IDS = frozenset(rule.id for rule in ALL_RULES)

__all__ = ["ALL_RULES", "ALL_RULE_IDS", "Context", "Rule", "get_rules"]


def get_rules(ignore_ids: Iterable[str] = ()) -> list[Rule]:
    ignore = set(ignore_ids)
    return [rule() for rule in ALL_RULES if rule.id not in ignore]
