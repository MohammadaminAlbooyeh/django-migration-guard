from __future__ import annotations

import pytest

from django_migration_guard.git import GitError, changed_files


def test_added_and_modified_but_not_deleted(repo, monkeypatch):
    (repo.root / "gone.py").write_text("x = 1\n")
    (repo.root / "kept.py").write_text("x = 1\n")
    repo.git("checkout", "-q", "main")
    repo.commit("files")
    repo.git("checkout", "-q", "-B", "feature")
    (repo.root / "gone.py").unlink()
    (repo.root / "kept.py").write_text("x = 2\n")
    (repo.root / "new file é.py").write_text("")
    (repo.root / "notes.md").write_text("")
    repo.commit("changes")

    # Paths are found from any directory inside the repository.
    monkeypatch.chdir(repo.app)
    names = sorted(path.name for path in changed_files("main"))
    assert names == ["kept.py", "new file é.py"]


def test_unknown_base_raises(repo, monkeypatch):
    monkeypatch.chdir(repo.root)
    with pytest.raises(GitError):
        changed_files("nope")
