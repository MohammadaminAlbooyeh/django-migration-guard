"""Load migrations through Django, without a database connection."""

import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class LoadedMigration:
    key: tuple  # (app_label, migration_name)
    migration: object
    path: Path
    relative: str
    added: bool
    replaces: list


def setup_django(settings_module):
    # Console scripts do not put the working directory on sys.path.
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    os.environ["DJANGO_SETTINGS_MODULE"] = settings_module
    import django

    django.setup()


def build_loader():
    """A MigrationLoader that keeps squashed *and* replaced migrations in its graph."""
    from django.db.migrations.loader import MigrationLoader

    class Loader(MigrationLoader):
        def load_disk(self):
            super().load_disk()
            self.original_replaces = {}
            for key, migration in self.disk_migrations.items():
                self.original_replaces[key] = list(migration.replaces)
                migration.replaces = []

    # A connection of None means no query is ever made.
    return Loader(None, ignore_no_migrations=True)


def load_migrations(files, settings_module):
    """Return (loader, migrations in dependency order, files Django does not know)."""
    setup_django(settings_module)
    loader = build_loader()

    by_path = {}
    for key, migration in loader.disk_migrations.items():
        module = sys.modules[type(migration).__module__]
        by_path[Path(module.__file__).resolve()] = key

    wanted = {}
    unmatched = []
    for changed in files:
        key = by_path.get(changed.path)
        if key is None:
            unmatched.append(changed.relative)
        else:
            wanted[key] = changed

    order = {}
    for leaf in sorted(loader.graph.leaf_nodes()):
        for key in loader.graph.forwards_plan(leaf):
            order.setdefault(key, len(order))

    migrations = [
        LoadedMigration(
            key=key,
            migration=loader.disk_migrations[key],
            path=changed.path,
            relative=changed.relative,
            added=changed.added,
            replaces=loader.original_replaces[key],
        )
        for key, changed in sorted(wanted.items(), key=lambda item: order[item[0]])
    ]
    return loader, migrations, unmatched
