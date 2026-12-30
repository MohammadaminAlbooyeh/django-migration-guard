from __future__ import annotations

import types

import django_migration_guard.cli as cli


def _argv(*args):
    return ["--settings", "x.y", *args]


def test_clean_returns_zero(monkeypatch):
    monkeypatch.setattr(cli.django, "setup", lambda: None)
    monkeypatch.setattr(cli, "changed_migrations", lambda base: [])
    monkeypatch.setattr(cli, "load_changed_migrations", lambda changes: [])
    monkeypatch.setattr(
        cli,
        "analyze",
        lambda migrations, **kw: types.SimpleNamespace(
            findings=[], error_count=0, warning_count=0
        ),
    )
    monkeypatch.setattr(
        cli, "ConsoleReporter", lambda: types.SimpleNamespace(report=lambda *a, **k: 0)
    )
    assert cli.main(_argv()) == 0


def test_errors_return_one(monkeypatch):
    monkeypatch.setattr(cli.django, "setup", lambda: None)
    monkeypatch.setattr(cli, "changed_migrations", lambda base: [("app", "0001")])
    monkeypatch.setattr(cli, "load_changed_migrations", lambda changes: [])
    monkeypatch.setattr(
        cli,
        "analyze",
        lambda migrations, **kw: types.SimpleNamespace(
            findings=[], error_count=1, warning_count=0
        ),
    )
    monkeypatch.setattr(
        cli, "ConsoleReporter", lambda: types.SimpleNamespace(report=lambda *a, **k: 1)
    )
    assert cli.main(_argv()) == 1
