from __future__ import annotations

from typing import Iterable

from django.apps import apps
from django.db.migrations.loader import MigrationLoader


def load_changed_migrations(changes: Iterable[tuple[str, str]]) -> list:
    """Load specific migrations via Django's MigrationLoader."""
    if not apps.ready:
        apps.populate(list(apps.app_configs.keys()))
    loader = MigrationLoader(connection=None)
    loader.build_graph()
    loaded: list = []
    for app_label, name in changes:
        key = (app_label, name)
        migration = loader.migrations.get(key)
        if migration is not None:
            loaded.append(migration)
    return loaded
