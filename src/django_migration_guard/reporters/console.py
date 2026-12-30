from __future__ import annotations


class ConsoleReporter:
    def report(
        self,
        findings: list,
        error_count: int,
        warning_count: int,
        *,
        fail_on: str = "error",
    ) -> int:
        if not findings:
            print("django-migration-guard: no findings.")
            return 0
        for f in findings:
            tag = f.severity.value.upper()
            print(f"[{f.rule_id}] {tag}: {f.message}  ({f.migration} :: {f.operation})")
            print(f"    safer: {f.safer_approach}")
        print(f"\n{error_count} error(s), {warning_count} warning(s).")
        if fail_on == "error" and error_count:
            return 1
        if fail_on == "warning" and (error_count or warning_count):
            return 1
        return 0
