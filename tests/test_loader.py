from __future__ import annotations

from django_migration_guard.loader import load_changed_migrations

from .conftest import SAMPLE

MIGRATIONS = SAMPLE / "migrations"


def test_loads_in_dependency_order_with_prior_state():
    loaded = load_changed_migrations(
        [MIGRATIONS / "0003_risky.py", MIGRATIONS / "0002_safe.py"]
    )
    assert [m.name for m in loaded] == ["0002_safe", "0003_risky"]
    fields = loaded[0].state.models["sample_project", "book"].fields
    assert "subtitle" not in fields


def test_unrelated_files_are_skipped(capsys):
    assert load_changed_migrations([SAMPLE / "models.py"]) == []
    assert capsys.readouterr().err == ""


def test_migration_outside_installed_apps_is_mentioned(tmp_path, capsys):
    path = tmp_path / "migrations" / "0001_initial.py"
    assert load_changed_migrations([path]) == []
    assert "not a migration of an installed app" in capsys.readouterr().err
