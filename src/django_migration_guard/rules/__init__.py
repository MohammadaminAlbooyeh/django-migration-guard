from __future__ import annotations

from typing import Iterable

from .base import Rule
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

RULES_BY_ID = {rule.id: rule for rule in ALL_RULES}

ALL_RULE_IDS = sorted(RULES_BY_ID)


def get_rules(
    rule_ids: Iterable[str] | None = None, ignore_ids: Iterable[str] = ()
) -> list[Rule]:
    ignore = set(ignore_ids)
    if rule_ids:
        selected = [RULES_BY_ID[rid] for rid in rule_ids if rid in RULES_BY_ID]
    else:
        selected = list(ALL_RULES)
    return [rule() for rule in selected if rule.id not in ignore]
