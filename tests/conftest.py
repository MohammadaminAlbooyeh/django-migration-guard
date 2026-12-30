import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SAMPLE = Path(__file__).parent / "sample_project"

MIGRATION = """from django.db import migrations, models
from django.contrib.postgres.operations import AddConstraintNotValid, AddIndexConcurrently


class Migration(migrations.Migration):
    {extra}
    dependencies = [("shop", "{parent}")]
    operations = [
        {operations}
    ]
"""


class Project:
    """A throwaway git copy of the sample project, on a feature branch."""

    def __init__(self, root):
        self.root = root
        self.last = "0001_initial"
        self.count = 1

    def git(self, *args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
        )

    def write(self, name, text):
        (self.root / name).write_text(text)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "change", "--allow-empty")

    def migration(self, *operations, extra="", header=""):
        self.count += 1
        name = f"{self.count:04d}_step"
        body = MIGRATION.format(
            parent=self.last, operations="\n        ".join(f"{o}," for o in operations), extra=extra
        )
        self.write(f"shop/migrations/{name}.py", header + body)
        self.last = name
        return name

    def run(self, *args):
        """Run the CLI in a subprocess, because Django can only be set up once per process."""
        self.commit()
        return subprocess.run(
            [sys.executable, "-m", "django_migration_guard.cli", "check"]
            + ["--base", "main", "--settings", "sample.settings", *args],
            cwd=self.root,
            capture_output=True,
            text=True,
        )


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "project"
    shutil.copytree(SAMPLE, root, ignore=shutil.ignore_patterns("__pycache__"))
    result = Project(root)
    result.write(".gitignore", "__pycache__/\n")
    result.git("init", "-q", "-b", "main")
    result.commit()
    result.git("checkout", "-qb", "feature")
    return result
