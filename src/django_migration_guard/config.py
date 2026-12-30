from __future__ import annotations

import sys
from typing import Any

from django_migration_guard.rules import ALL_RULE_IDS

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib


class ConfigError(ValueError):
    pass


def load_config(path: str = "pyproject.toml") -> dict[str, Any]:
    try:
        with open(path, "rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError:
        return {}
    config = data.get("tool", {}).get("django-migration-guard", {})

    unknown = set(config) - {"ignore_rules", "exclude_apps", "fail_on"}
    if unknown:
        raise ConfigError(f"unknown setting(s): {', '.join(sorted(unknown))}")
    for key in ("ignore_rules", "exclude_apps"):
        value = config.get(key, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise ConfigError(f"{key} must be a list of strings")
    bad_rules = set(config.get("ignore_rules", [])) - ALL_RULE_IDS
    if bad_rules:
        raise ConfigError(f"unknown rule id(s): {', '.join(sorted(bad_rules))}")
    if config.get("fail_on", "error") not in ("error", "warning"):
        raise ConfigError('fail_on must be "error" or "warning"')
    return config
