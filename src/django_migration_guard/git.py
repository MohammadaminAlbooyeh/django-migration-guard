from __future__ import annotations

import subprocess
from pathlib import PurePosixPath


def changed_migrations(base: str = "origin/main") -> list[tuple[str, str]]:
    """Return [(app_label, migration_name)] for migration files changed between base and HEAD."""
    try:
        output = subprocess.check_output(
            ["git", "diff", "--name-only", f"{base}..HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        try:
            output = subprocess.check_output(
                ["git", "diff", "--name-only", base],
                text=True,
                stderr=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            return []
    result: list[tuple[str, str]] = []
    for line in output.splitlines():
        line = line.strip()
        if not line or "/migrations/" not in line:
            continue
        if line.endswith("__init__.py") or line.endswith(".pyc"):
            continue
        parts = PurePosixPath(line).parts
        if "migrations" not in parts:
            continue
        idx = parts.index("migrations")
        if idx < 1:
            continue
        app_label = parts[idx - 1]
        name = PurePosixPath(parts[-1]).stem
        result.append((app_label, name))
    return result
