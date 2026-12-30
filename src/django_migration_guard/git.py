"""Find the migration files a branch adds or changes."""

import subprocess
from dataclasses import dataclass
from pathlib import Path


class GitError(Exception):
    pass


@dataclass(frozen=True)
class ChangedFile:
    path: Path  # absolute
    relative: str  # relative to the repository root
    added: bool


def _git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise GitError(
            f"git {args[0]} failed: {result.stderr.strip()} (in CI, check out with fetch-depth: 0)"
        )
    return result.stdout


def is_migration_file(name):
    path = Path(name)
    # Django ignores modules whose names start with "_" or "~".
    return path.suffix == ".py" and path.parent.name == "migrations" and path.name[0] not in "_~"


def changed_migration_files(base):
    """Migration files added or changed between the merge base of ``base`` and HEAD."""
    if base.startswith("-"):
        raise GitError(f"invalid base revision: {base}")
    root = Path(_git("rev-parse", "--show-toplevel").strip())
    output = _git("diff", "--name-status", "-z", "-M", "--diff-filter=AMR", f"{base}...HEAD", "--")

    fields = iter(output.split("\0"))
    files = []
    for status in fields:
        if not status:
            continue
        name = next(fields)
        if status.startswith("R"):
            name = next(fields)  # the new name follows the old one
        if is_migration_file(name):
            files.append(ChangedFile((root / name).resolve(), name, status == "A"))
    return files
