from __future__ import annotations

import json
import urllib.error

import pytest

from django_migration_guard.analyzer import AnalysisResult
from django_migration_guard.models import Finding, Severity
from django_migration_guard.reporters import github

RESULT = AnalysisResult(
    [Finding("DMG002", Severity.ERROR, "msg", "fix", "shop.0002", "RemoveField")]
)


@pytest.fixture
def calls(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"number": 7}}))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    monkeypatch.delenv("GITHUB_API_URL", raising=False)
    return []


def _fake(monkeypatch, calls, comments):
    def request(url, token, method="GET", body=None):
        calls.append((method, url))
        return comments

    monkeypatch.setattr(github, "_request", request)


def test_creates_a_comment(monkeypatch, calls):
    _fake(monkeypatch, calls, [])
    github.report(RESULT)
    assert calls[-1] == ("POST", "https://api.github.com/repos/o/r/issues/7/comments")


def test_updates_the_existing_comment_even_when_clean(monkeypatch, calls):
    _fake(monkeypatch, calls, [{"url": "u/1", "body": github.MARKER}])
    github.report(AnalysisResult([]))
    assert calls[-1] == ("PATCH", "u/1")


def test_no_comment_when_clean(monkeypatch, calls):
    _fake(monkeypatch, calls, [])
    github.report(AnalysisResult([]))
    assert [method for method, _ in calls] == ["GET"]


def test_read_only_token_only_warns(monkeypatch, calls, capsys):
    def forbidden(*args, **kwargs):
        raise urllib.error.HTTPError("u", 403, "Forbidden", None, None)

    monkeypatch.setattr(github, "_request", forbidden)
    github.report(RESULT)
    assert "could not post" in capsys.readouterr().err
