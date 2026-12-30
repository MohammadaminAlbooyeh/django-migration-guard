import json

from django_migration_guard.models import Finding, Severity
from django_migration_guard.reporters import github

REMOVE = 'migrations.RemoveField("customer", "age")'


def test_no_migrations(project):
    result = project.run()
    assert result.returncode == 0
    assert "Checked 0 migration(s)" in result.stdout


def test_error_exit_code_and_location(project):
    project.migration(REMOVE)
    result = project.run()
    assert result.returncode == 1
    assert "shop/migrations/0002_step.py:9: DMG002 error" in result.stdout


def test_ignore_comment(project):
    project.migration(REMOVE, header="# dmg: ignore DMG002\n")
    assert project.run().returncode == 0


def test_config(project):
    project.write("pyproject.toml", '[tool.django-migration-guard]\nignore_rules = ["DMG002"]\n')
    project.migration(REMOVE, 'migrations.RunSQL("SELECT 1")')
    result = project.run()
    assert result.returncode == 0
    assert "DMG007" in result.stdout

    project.write("pyproject.toml", '[tool.django-migration-guard]\nfail_on = "warning"\n')
    assert project.run().returncode == 1

    project.write("pyproject.toml", '[tool.django-migration-guard]\nexclude_apps = ["shop"]\n')
    assert project.run().returncode == 0


def test_bad_config_is_a_tool_failure(project):
    project.write("pyproject.toml", '[tool.django-migration-guard]\nfail_on = "never"\n')
    assert project.run().returncode == 2


def test_tool_failures(project):
    project.migration(REMOVE)
    assert project.run("--base", "no-such-ref").returncode == 2
    assert project.run("--settings", "missing.settings").returncode == 2


def test_comment_is_updated_not_duplicated(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"number": 7}}))
    env = {"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GITHUB_EVENT_PATH": str(event)}
    comments, calls = [], []

    def fake(method, url, token, payload=None):
        calls.append(method)
        if method == "GET":
            return comments
        if method == "POST":
            comments.append({"id": 1, "user": {"type": "Bot"}, "body": payload["body"]})
        return {}

    monkeypatch.setattr(github, "_request", fake)
    finding = Finding("DMG002", "a | b", Severity.ERROR, "later", path="x.py", line=3)
    github.post_comment([finding], 1, [], env)
    github.post_comment([], 1, [], env)
    assert calls == ["GET", "POST", "GET", "PATCH"]
    assert "a \\| b" in comments[0]["body"]


def test_clean_run_creates_no_comment(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"number": 7}}))
    env = {"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GITHUB_EVENT_PATH": str(event)}
    calls = []
    monkeypatch.setattr(github, "_request", lambda m, *a: calls.append(m) or [])
    github.post_comment([], 1, [], env)
    assert calls == ["GET"]
