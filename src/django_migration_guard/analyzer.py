"""Analyzer: run rules over loaded migrations and apply ignores."""

from django_migration_guard.models import Finding


def analyze(migrations, config):
    findings = []
    ignore_rules = set(config.get("ignore_rules", []))
    exclude_apps = set(config.get("exclude_apps", []))

    for key, migration in (migrations or {}).items():
        app_label = getattr(migration, "app_label", None) or (key[0] if isinstance(key, tuple) else "")
        if app_label in exclude_apps:
            continue
        for op in getattr(migration, "operations", []):
            for rule in _rules():
                f = rule.check(migration, op)
                if f is None:
                    continue
                if f.rule_id in ignore_rules:
                    continue
                findings.append(f)
    return findings


def _rules():
    from django_migration_guard.rules import REGISTRY

    return REGISTRY
