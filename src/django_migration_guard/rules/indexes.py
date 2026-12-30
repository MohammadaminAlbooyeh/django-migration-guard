from __future__ import annotations

from typing import Iterable

try:
    from django.contrib.postgres.operations import AddIndexConcurrently  # noqa: F401
except Exception:  # pragma: no cover - postgres contrib may not be unavailable
    AddIndexConcurrently = None  # type: ignore[assignment,misc]

from django.db.migrations.operations import AddIndex

from django_migration_guard.models import Severity
from django_migration_guard.rules.base import Rule, RuleMatch


class DMG001AddIndexConcurrently(Rule):
    id = "DMG001"
    severity = Severity.ERROR
    safer_approach = "Use AddIndexConcurrently with atomic = False"

    def check(self, operation: AddIndex, migration: str) -> Iterable[RuleMatch]:
        if isinstance(operation, AddIndex):
            yield RuleMatch(
                rule_id=self.id,
                severity=self.severity,
                message=f"AddIndex on {operation.model_name}.{operation.name} may lock the table.",
                safer_approach=self.safer_approach,
                migration=migration,
                operation="AddIndex",
                location=None,
            )
