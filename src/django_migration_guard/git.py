"""List the Python files a pull request adds or changes."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def _git(*args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", *args], text=True, stderr=subprocess.PIPE, encoding="utf-8"
        )
    except FileNotFoundError as exc:
        raise GitError("git is not installed") from exc
    except subprocess.CalledProcessError as exc:
        raise GitError((exc.stderr or "").strip() or f"git {args[0]} failed") from exc


def changed_files(base: str = "origin/main") -> list[Path]:
    """Return the .py files added, modified or renamed since `base` forked from HEAD."""
    root = Path(_git("rev-parse", "--show-toplevel").rstrip("\n"))
    try:
        # Three dots: compare with the merge base, so that commits which landed
        # on the base branch after this one forked are not reported.
        output = _git(
            "diff",
            "--name-only",
            "-z",
            "--no-relative",
            "--diff-filter=AMR",
            f"{base}...HEAD",
            "--",
        )
    except GitError as exc:
        raise GitError(
            f"cannot diff against {base!r}: {exc} "
            "(in CI, check out the full history with fetch-depth: 0)"
        ) from exc
    return [
        Path(os.path.realpath(root / name))
        for name in output.split("\0")
        if name.endswith(".py")
    ]
