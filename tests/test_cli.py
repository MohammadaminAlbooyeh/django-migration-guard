"""End to end: the installed command against a real git repository."""

from __future__ import annotations

import pytest


def test_no_changes_is_clean(repo):
    run = repo.guard()
    assert run.returncode == 0, run.stderr
    assert "no findings" in run.stdout


def test_safe_migration_is_clean(repo):
    repo.add_sample("0002_safe")
    run = repo.guard()
    assert run.returncode == 0, run.stdout + run.stderr
    assert "no findings" in run.stdout


def test_risky_migration_fails(repo):
    repo.add_sample("0002_safe")
    repo.add_sample("0003_risky")
    run = repo.guard()
    assert run.returncode == 1, run.stderr
    for rule_id in ("DMG001", "DMG002", "DMG004", "DMG006", "DMG007"):
        assert rule_id in run.stdout
    assert "3 error(s), 2 warning(s)." in run.stdout


def test_commits_on_base_are_not_reported(repo):
    repo.git("checkout", "-q", "main")
    repo.add_sample("0002_safe")
    repo.add_sample("0003_risky")
    repo.git("checkout", "-q", "feature")
    repo.commit("unrelated")
    assert repo.guard().returncode == 0


def test_ignore_comment(repo):
    repo.add_sample("0002_safe")
    path = repo.add_sample("0003_risky")
    path.write_text("# dmg: ignore DMG001, DMG002, DMG004\n" + path.read_text())
    repo.commit("ignore")
    run = repo.guard()
    assert run.returncode == 0, run.stdout + run.stderr
    assert "0 error(s), 2 warning(s)." in run.stdout
    assert repo.guard("--fail-on", "warning").returncode == 1


def test_configuration(repo):
    repo.add_sample("0002_safe")
    repo.add_sample("0003_risky")
    config = repo.root / "pyproject.toml"
    config.write_text('[tool.django-migration-guard]\nexclude_apps=["sample_project"]')
    assert repo.guard().returncode == 0


@pytest.mark.parametrize(
    "setting", ['fail_on="never"', 'ignore_rules=["DMG999"]', "typo=1"]
)
def test_bad_configuration(repo, setting):
    repo.add_sample("0002_safe")
    (repo.root / "pyproject.toml").write_text(
        f"[tool.django-migration-guard]\n{setting}"
    )
    assert repo.guard().returncode == 2


def test_unknown_base_is_a_tool_failure(repo):
    run = repo.guard("--base", "origin/nope")
    assert run.returncode == 2
    assert "fetch-depth" in run.stderr


def test_broken_migration_is_a_tool_failure(repo):
    (repo.app / "migrations" / "0002_broken.py").write_text("import nope\n")
    repo.commit("broken")
    assert repo.guard().returncode == 2
