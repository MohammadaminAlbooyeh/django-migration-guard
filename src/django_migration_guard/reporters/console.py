from __future__ import annotations

from django_migration_guard.analyzer import AnalysisResult


def report(result: AnalysisResult) -> None:
    if not result.findings:
        print("django-migration-guard: no findings.")
        return
    for f in result.findings:
        print(
            f"[{f.rule_id}] {f.severity.value.upper()}: {f.message}  "
            f"({f.migration} :: {f.operation})"
        )
        print(f"    safer: {f.safer_approach}")
    print(f"\n{result.error_count} error(s), {result.warning_count} warning(s).")
