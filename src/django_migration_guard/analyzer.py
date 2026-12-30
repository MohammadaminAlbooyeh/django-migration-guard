from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from django.db.migrations.operations.models import CreateModel

from django_migration_guard.models import Finding, Severity
from django_migration_guard.rules import get_rules


@dataclass
class AnalysisResult:
    findings: list[Finding]
    error_count: int
    warning_count: int


def analyze(
    migrations,
    *,
    ignore_ids: Iterable[str] = (),
    exclude_apps: Iterable[str] = (),
) -> AnalysisResult:
    exclude = set(exclude_apps)
    rules = get_rules(ignore_ids=ignore_ids)

    # Models created in the same pull request are still empty, so skip them.
    created_models: set[str] = set()
    for migration in migrations:
        for operation in migration.operations:
            if isinstance(operation, CreateModel):
                created_models.add(operation.name.lower())

    findings: list[Finding] = []
    for migration in migrations:
        app_label = migration.app_label
        if app_label in exclude:
            continue
        migration_id = f"{app_label}.{migration.name}"
        for operation in migration.operations:
            model_name = getattr(operation, "model_name", None) or getattr(
                operation, "name", None
            )
            if model_name and model_name.lower() in created_models:
                continue
            for rule in rules:
                for match in rule.check(operation, migration_id):
                    findings.append(
                        Finding(
                            rule_id=match.rule_id,
                            severity=match.severity,
                            message=match.message,
                            safer_approach=match.safer_approach,
                            migration=migration_id,
                            operation=match.operation,
                            location=match.location,
                        )
                    )

    error_count = sum(1 for f in findings if f.severity == Severity.ERROR)
    warning_count = len(findings) - error_count
    return AnalysisResult(
        findings=findings, error_count=error_count, warning_count=warning_count
    )
