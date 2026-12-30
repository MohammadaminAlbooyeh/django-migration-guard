"""Configuration loading from pyproject.toml."""

import tomllib
from pathlib import Path


def load_config(path=None):
    if path is None:
        path = Path("pyproject.toml")
    if not path.exists():
        return {}
    with path.open("rb") as fh:
        data = tomllib.load(fh)
    return data.get("tool", {}).get("django-migration-guard", {})
