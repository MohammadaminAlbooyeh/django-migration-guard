"""Run the rules over migrations and apply ignores."""

from __future__ import annotations

import contextlib
import io
import re
import tokenize
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from django.db.migrations.operations import (
    CreateModel,
    DeleteModel,
    RenameModel,
    RunPython,
    RunSQL,
    SeparateDatabaseAndState,
)

from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules import Context, Rule, get_rules

_IGNORE = re.compile(r"#\s*dmg:\s*ignore\s+(DMG\d+(?:\s*,\s*DMG\d+)*)")


@dataclass
class AnalysisResult:
    findings: list[Finding]

    @property
    def error_count(self) -> int:
        return sum(f.severity == Severity.ERROR for f in self.findings)

    @property
    def warning_count(self) -> int:
        return len(self.findings) - self.error_count


def ignored_in_file(path: Path) -> set[str]:
    """Rule ids silenced by `# dmg: ignore ...` comments in a migration file."""
    with tokenize.open(path) as fh:
        source = fh.read()
    ignored: set[str] = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            for match in _IGNORE.finditer(token.string):
                ignored.update(re.findall(r"DMG\d+", match.group(1)))
    return ignored


def analyze(
    migrations,
    *,
    ignore_ids: Iterable[str] = (),
    exclude_apps: Iterable[str] = (),
) -> AnalysisResult:
    """Check `migrations`, which must be ordered ancestors first."""
    exclude = set(exclude_apps)
    rules = get_rules(ignore_ids)

    # Tables created by this pull request are still empty.
    created: set[tuple[str, str]] = set()
    findings: list[Finding] = []
    for migration in migrations:
        app_label = migration.app_label
        path = getattr(migration, "path", None)
        silenced = ignored_in_file(path) if path else set()
        state = getattr(migration, "state", None)
        context = Context(
            app_label=app_label,
            migration=f"{app_label}.{migration.name}",
            atomic=getattr(migration, "atomic", True),
            state=state.clone() if state is not None else None,
        )
        found = _check(migration.operations, context, rules, created)
        if app_label not in exclude:
            findings.extend(f for f in found if f.rule_id not in silenced)
    return AnalysisResult(findings)


def _check(
    operations,
    context: Context,
    rules: list[Rule],
    created: set[tuple[str, str]],
) -> list[Finding]:
    findings: list[Finding] = []
    for operation in operations:
        if isinstance(operation, SeparateDatabaseAndState):
            # Only the database side touches the database.
            database = Context(
                app_label=context.app_label,
                migration=context.migration,
                atomic=context.atomic,
                state=context.state.clone() if context.state is not None else None,
            )
            findings += _check(operation.database_operations, database, rules, created)
        else:
            if not _on_new_table(operation, context, created):
                for rule in rules:
                    findings += rule.check(operation, context)
            _track(operation, context.app_label, created)
        _advance(operation, context)
    return findings


def _on_new_table(operation, context: Context, created) -> bool:
    if isinstance(operation, (RunPython, RunSQL)):
        return False
    if isinstance(operation, RenameModel):
        name = operation.old_name
    else:
        name = getattr(operation, "model_name", None) or getattr(operation, "name", "")
    key = (context.app_label, str(name).lower())
    if key in created:
        return True
    # Proxy and unmanaged models have no table that Django would change.
    if context.state is None or key not in context.state.models:
        return False
    options = context.state.models[key].options
    return bool(options.get("proxy")) or not options.get("managed", True)


def _track(operation, app_label: str, created: set[tuple[str, str]]) -> None:
    if isinstance(operation, CreateModel):
        created.add((app_label, operation.name_lower))
    elif isinstance(operation, DeleteModel):
        created.discard((app_label, operation.name_lower))
    elif (
        isinstance(operation, RenameModel)
        and (app_label, operation.old_name_lower) in created
    ):
        created.discard((app_label, operation.old_name_lower))
        created.add((app_label, operation.new_name_lower))


def _advance(operation, context: Context) -> None:
    if context.state is None:
        return
    # database_operations may name models that the state no longer has.
    with contextlib.suppress(KeyError):
        operation.state_forwards(context.app_label, context.state)
