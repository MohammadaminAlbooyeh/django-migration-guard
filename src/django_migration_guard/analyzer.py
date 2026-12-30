"""Run the rules over the changed migrations and apply ignores."""

import ast
import re
import tokenize

from django_migration_guard.rules import REGISTRY
from django_migration_guard.rules.base import Context

IGNORE_COMMENT = re.compile(r"#\s*dmg:\s*ignore\s+(DMG\d+(?:\s*,\s*DMG\d+)*)")


def analyze(loader, migrations, config):
    findings = []
    # Models whose tables are created by this change, so they are still empty.
    new_models = set()

    for loaded in migrations:
        app_label, name = loaded.key
        # A squash of migrations that already exist does not run on deployed databases.
        if loaded.replaces and all(tuple(key) in loader.disk_migrations for key in loaded.replaces):
            continue

        state = loader.project_state(loaded.key, at_end=False)
        ignored = config.ignore_rules | ignored_rules(loaded.path)
        lines = operation_lines(loaded.path)

        for index, operation in enumerate(loaded.migration.operations):
            found = _check_operation(operation, loaded, state, new_models)
            for finding in found:
                if finding.rule_id in ignored or app_label in config.exclude_apps:
                    continue
                finding.migration = f"{app_label}.{name}"
                finding.path = loaded.relative
                finding.line = lines[index] if index < len(lines) else 0
                findings.append(finding)
    return findings


def _check_operation(operation, loaded, state, new_models):
    """Check one operation and advance ``state`` past it."""
    from django.db.migrations.operations import CreateModel, RenameModel, SeparateDatabaseAndState

    app_label = loaded.key[0]

    if isinstance(operation, SeparateDatabaseAndState):
        # Only the database operations touch the database.
        database_state = state.clone()
        findings = []
        for inner in operation.database_operations:
            findings += _check_operation(inner, loaded, database_state, new_models)
        operation.state_forwards(app_label, state)
        return findings

    before = state.clone()
    operation.state_forwards(app_label, state)
    context = Context(app_label, loaded.migration, before, state, new_models)

    findings = []
    for rule in REGISTRY:
        finding = rule.check(operation, context)
        if finding is not None:
            finding.operation = type(operation).__name__
            findings.append(finding)

    if loaded.added and isinstance(operation, CreateModel):
        new_models.add((app_label, operation.name_lower))
    elif isinstance(operation, RenameModel) and (app_label, operation.old_name_lower) in new_models:
        new_models.add((app_label, operation.new_name_lower))
    if type(operation).__name__ == "DeleteModel":
        new_models.discard((app_label, operation.name_lower))
    return findings


def ignored_rules(path):
    """Rule IDs silenced by ``# dmg: ignore`` comments anywhere in the file."""
    ignored = set()
    with tokenize.open(path) as handle:
        for token in tokenize.generate_tokens(handle.readline):
            if token.type == tokenize.COMMENT:
                match = IGNORE_COMMENT.search(token.string)
                if match:
                    ignored.update(rule.strip() for rule in match.group(1).split(","))
    return frozenset(ignored)


def operation_lines(path):
    """Line number of each entry in the ``operations = [...]`` list, if it is a literal."""
    with tokenize.open(path) as handle:
        tree = ast.parse(handle.read())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and any(getattr(target, "id", None) == "operations" for target in node.targets)
            and isinstance(node.value, ast.List)
        ):
            return [element.lineno for element in node.value.elts]
    return []
