from __future__ import annotations

import subprocess

import django_migration_guard.git as git


def test_changed_migrations_parses(monkeypatch):
    output = (
        "myapp/migrations/0004_add_field.py\n"
        "otherapp/migrations/0001_initial.py\n"
        "myapp/migrations/__init__.py\n"
        "README.md\n"
        "docs/something.md\n"
    )
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **k: output)
    result = git.changed_migrations("origin/main")
    assert ("myapp", "0004_add_field") in result
    assert ("otherapp", "0001_initial") in result
    assert ("myapp", "__init__") not in result


def test_changed_migrations_empty(monkeypatch):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **k: "")
    assert git.changed_migrations("origin/main") == []


def test_changed_migrations_on_error(monkeypatch):
    def boom(*a, **k):
        raise subprocess.CalledProcessError(128, "git")

    monkeypatch.setattr(subprocess, "check_output", boom)
    assert git.changed_migrations("origin/main") == []
