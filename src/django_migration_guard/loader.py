"""Map changed files to Django migrations."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from django.db.migrations import Migration
from django.db.migrations.loader import MigrationLoader
from django.db.migrations.state import ProjectState


@dataclass
class LoadedMigration:
    migration: Migration
    path: Path
    state: ProjectState
    """Project state immediately before the migration runs."""

    @property
    def app_label(self) -> str:
        return self.migration.app_label

    @property
    def name(self) -> str:
        return self.migration.name

    @property
    def atomic(self) -> bool:
        return self.migration.atomic

    @property
    def operations(self) -> list:
        return self.migration.operations


def load_changed_migrations(paths: Iterable[Path]) -> list[LoadedMigration]:
    """Load the migrations defined in `paths`, ancestors first."""
    wanted = {Path(os.path.realpath(path)) for path in paths}
    # replace_migrations=False keeps every file in the graph, squashed or not.
    loader = MigrationLoader(None, replace_migrations=False)

    found: dict[tuple[str, str], Path] = {}
    for key, migration in loader.disk_migrations.items():
        module_file = sys.modules[type(migration).__module__].__file__
        if module_file is None:
            continue
        path = Path(os.path.realpath(module_file))
        if path in wanted:
            found[key] = path

    for path in sorted(wanted - set(found.values())):
        if path.parent.name == "migrations" and path.name != "__init__.py":
            print(
                f"django-migration-guard: skipping {path}: "
                "not a migration of an installed app",
                file=sys.stderr,
            )

    # A squash that only replaces migrations which already existed changes nothing.
    for key in list(found):
        replaces = loader.disk_migrations[key].replaces
        if replaces and not all(tuple(r) in found for r in replaces):
            del found[key]

    # An ancestor always has a shorter plan than its descendants.
    ordered = sorted(found, key=lambda k: (len(loader.graph.forwards_plan(k)), k))
    return [
        LoadedMigration(
            migration=loader.disk_migrations[key],
            path=found[key],
            state=loader.project_state(key, at_end=False),
        )
        for key in ordered
    ]
