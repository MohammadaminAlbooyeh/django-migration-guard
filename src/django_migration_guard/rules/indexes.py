from __future__ import annotations

from collections.abc import Iterable

from django.db.migrations.operations import AddIndex

from django_migration_guard.models import Finding
from django_migration_guard.rules.base import Context, Rule

# django.contrib.postgres needs a PostgreSQL driver to import, so these
# operations are recognised by name.
CONCURRENT_INDEX = "AddIndexConcurrently"


def is_named(operation: object, name: str) -> bool:
    return any(cls.__name__ == name for cls in type(operation).__mro__)


class DMG001AddIndexConcurrently(Rule):
    id = "DMG001"
    safer_approach = "Use AddIndexConcurrently with atomic = False"

    def check(self, operation, context: Context) -> Iterable[Finding]:
        if not isinstance(operation, AddIndex):
            return
        target = f"{operation.model_name} ({operation.index.name})"
        if not is_named(operation, CONCURRENT_INDEX):
            yield self.finding(
                operation,
                context,
                f"AddIndex on {target} blocks writes while the index is built.",
            )
        elif context.atomic:
            yield self.finding(
                operation,
                context,
                f"AddIndexConcurrently on {target} fails inside a transaction.",
                "Set atomic = False on the Migration class",
            )
