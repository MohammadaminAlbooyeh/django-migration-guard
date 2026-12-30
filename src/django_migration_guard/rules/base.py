from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterable

from django_migration_guard.models import Severity

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


@dataclass(frozen=True)
class RuleMatch:
    rule_id: str
    severity: Severity
    message: str
    safer_approach: str
    migration: str
    operation: str
    location: str | None = None


class Rule:
    id: str = ""
    severity: Severity = Severity.ERROR
    safer_approach: str = ""

    def check(self, operation: Operation, migration: str) -> Iterable[RuleMatch]:
        raise NotImplementedError
