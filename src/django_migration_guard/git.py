"""Git helpers for finding changed migration files."""

import subprocess


def changed_migration_files(base, head="HEAD"):
    out = subprocess.check_output(
        ["git", "diff", "--name-only", f"{base}..{head}"], text=True
    )
    return [
        line.strip()
        for line in out.splitlines()
        if line.strip().endswith(".py")
        and "/migrations/" in line.replace("\\", "/")
    ]
