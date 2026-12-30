from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import django
import pytest

os.environ["DJANGO_SETTINGS_MODULE"] = "tests.sample_project.settings"
django.setup()

SAMPLE = Path(__file__).parent / "sample_project"


class Repo:
    """A git repository holding a copy of the sample project."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.app = root / "sample_project"
        shutil.copytree(
            SAMPLE,
            self.app,
            ignore=shutil.ignore_patterns("__pycache__", "000[2-9]_*"),
        )
        (self.app / "settings.py").write_text(
            (SAMPLE / "settings.py")
            .read_text()
            .replace("tests.sample_project", "sample_project")
        )
        self.git("init", "-q", "-b", "main")
        self.commit("base")
        self.git("checkout", "-q", "-b", "feature")

    def git(self, *args: str) -> None:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(
            ["git", *identity, "-c", "commit.gpgsign=false", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
        )

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def add_sample(self, name: str) -> Path:
        target = self.app / "migrations" / f"{name}.py"
        shutil.copy(SAMPLE / "migrations" / f"{name}.py", target)
        self.commit(name)
        return target

    def guard(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        env.pop("DJANGO_SETTINGS_MODULE")
        # The installed script, so that the project is not on sys.path for free.
        script = shutil.which(
            "django-migration-guard", path=str(Path(sys.executable).parent)
        )
        assert script, 'install the package first: pip install -e ".[dev]"'
        return subprocess.run(
            [script, "check", "--base", "main"]
            + ["--settings", "sample_project.settings", *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
        )


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)
