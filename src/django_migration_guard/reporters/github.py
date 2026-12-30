"""Post one pull request comment, and keep it up to date on later pushes."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

from django_migration_guard.analyzer import AnalysisResult

MARKER = "<!-- django-migration-guard -->"
_LIMIT = 65_000  # GitHub rejects comments over 65536 characters.


def render(result: AnalysisResult) -> str:
    lines = [MARKER, "### django-migration-guard", ""]
    if not result.findings:
        lines.append("No risky migration operations found.")
        return "\n".join(lines)
    lines.append(f"{result.error_count} error(s), {result.warning_count} warning(s).")
    lines.append("")
    for f in result.findings:
        lines.append(
            f"- **{f.rule_id}** {f.severity.value} in `{f.migration}` "
            f"(`{f.operation}`): {f.message}"
        )
        lines.append(f"  - Safer: {f.safer_approach}")
    body = "\n".join(lines)
    if len(body) > _LIMIT:
        body = body[:_LIMIT] + "\n\n(truncated, see the job log)"
    return body


def _request(url: str, token: str, method: str = "GET", body: str | None = None) -> Any:
    request = urllib.request.Request(
        url,
        method=method,
        data=None if body is None else json.dumps({"body": body}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "django-migration-guard",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def _pull_request_number() -> int | None:
    path = os.environ.get("GITHUB_EVENT_PATH")
    if not path:
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh).get("pull_request", {}).get("number")


def _find_comment(comments_url: str, token: str) -> str | None:
    page = 1
    while True:
        comments = _request(f"{comments_url}?per_page=100&page={page}", token)
        for comment in comments:
            if (comment.get("body") or "").startswith(MARKER):
                return comment["url"]
        if len(comments) < 100:
            return None
        page += 1


def report(result: AnalysisResult) -> None:
    """Never raises: a failed comment must not change the outcome of the check."""
    try:
        token = os.environ.get("GITHUB_TOKEN")
        repository = os.environ.get("GITHUB_REPOSITORY")
        number = _pull_request_number()
        if not (token and repository and number):
            _warn("not a pull request run with GITHUB_TOKEN; no comment posted")
            return
        api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        comments_url = f"{api}/repos/{repository}/issues/{number}/comments"
        existing = _find_comment(comments_url, token)
        if existing:
            _request(existing, token, "PATCH", render(result))
        elif result.findings:
            _request(comments_url, token, "POST", render(result))
    except (OSError, ValueError, urllib.error.URLError) as exc:
        _warn(f"could not post the comment (read-only token on a fork?): {exc}")


def _warn(message: str) -> None:
    print(f"django-migration-guard: {message}", file=sys.stderr)
