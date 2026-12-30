"""Load migrations using Django's MigrationLoader."""

import os


def load_migrations(files, settings_module):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", settings_module)
    import django

    django.setup()

    from django.db.migrations.loader import MigrationLoader
    from django.db import connections

    loader = MigrationLoader(connections["default"], ignore_no_migrations=True)
    migrations = []
    for f in files:
        # Best-effort: collect migration modules already known to loader
        pass
    return loader.disk_migrations
