from __future__ import annotations

import subprocess


class GitHubReporter:
    def report(
        self,
        findings: list,
        error_count: int,
        warning_count: int,
    ) -> None:
        if not findings:
            return
        lines = ["# django-migration-guard findings", ""]
        for f in findings:
            lines.append(
                f"- [{f.rule_id}] {f.severity.value}: {f.message} — {f.migration} ({f.operation})"
            )
            lines.append(f"  - Safer: {f.safer_approach}")
        lines.append(f"\n{error_count} error(s), {warning_count} warning(s).")
        comment = "\n".join(lines)
        try:
            subprocess.run(
                ["gh", "pr", "comment", "--body-file", "-"],
                input=comment,
                text=True,
                check=False,
            )
        except FileNotFoundError:
            print(comment)
