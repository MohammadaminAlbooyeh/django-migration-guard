from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from django_migration_guard.models import Finding, Severity

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation
    from django.db.migrations.state import ProjectState


@dataclass
class Context:
    """What a rule may know about the operation it is checking."""

    app_label: str
    migration: str
    atomic: bool = True
    state: ProjectState | None = None
    """Project state immediately before the operation."""


class Rule:
    id: str = ""
    severity: Severity = Severity.ERROR
    safer_approach: str = ""

    def check(self, operation: Operation, context: Context) -> Iterable[Finding]:
        raise NotImplementedError

    def finding(
        self,
        operation: Operation,
        context: Context,
        message: str,
        safer_approach: str | None = None,
    ) -> Finding:
        return Finding(
            rule_id=self.id,
            severity=self.severity,
            message=message,
            safer_approach=safer_approach or self.safer_approach,
            migration=context.migration,
            operation=type(operation).__name__,
        )
