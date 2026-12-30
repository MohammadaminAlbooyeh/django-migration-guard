"""Read ``[tool.django-migration-guard]`` from pyproject.toml."""

import sys
from dataclasses import dataclass
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    ignore_rules: frozenset = frozenset()
    exclude_apps: frozenset = frozenset()
    fail_on: str = "error"


def load_config(path=Path("pyproject.toml")):
    path = Path(path)
    if not path.exists():
        return Config()
    with path.open("rb") as handle:
        data = tomllib.load(handle).get("tool", {}).get("django-migration-guard", {})

    unknown = set(data) - {"ignore_rules", "exclude_apps", "fail_on"}
    if unknown:
        raise ConfigError(f"unknown option(s): {', '.join(sorted(unknown))}")
    for key in ("ignore_rules", "exclude_apps"):
        value = data.get(key, [])
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise ConfigError(f"{key} must be a list of strings")
    fail_on = data.get("fail_on", "error")
    if fail_on not in ("error", "warning"):
        raise ConfigError('fail_on must be "error" or "warning"')

    return Config(
        ignore_rules=frozenset(data.get("ignore_rules", [])),
        exclude_apps=frozenset(data.get("exclude_apps", [])),
        fail_on=fail_on,
    )
