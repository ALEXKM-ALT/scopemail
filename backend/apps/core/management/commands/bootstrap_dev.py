"""Create the unmanaged mail tables for a local SQLite development database.

Production gets these tables from ``provisioning/docker/init-db.sh``. The models
are ``managed = False``, so ``migrate`` only stores their state; without this
step a fresh SQLite checkout cannot create a user or render the console.
"""

from __future__ import annotations

from unittest.mock import patch

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    help = 'Create unmanaged mail tables in the SQLite development database.'

    def handle(self, *args, **options) -> None:
        if connection.vendor != 'sqlite':
            raise CommandError(
                'bootstrap_dev is only for SQLite. Production creates these tables in init-db.sh.'
            )

        existing = set(connection.introspection.table_names())
        created: list[str] = []

        models = [
            model
            for model in apps.get_models()
            if not model._meta.managed and model._meta.db_table not in existing
        ]
        for model in sorted(models, key=lambda item: item._meta.db_table):
            with (
                patch.object(model._meta, 'managed', True),
                connection.schema_editor(atomic=False) as editor,
            ):
                editor.create_model(model)
            existing.add(model._meta.db_table)
            created.append(model._meta.db_table)

        if created:
            self.stdout.write(f'Created: {", ".join(created)}')
        else:
            self.stdout.write('Unmanaged mail tables already exist.')
