from __future__ import annotations

from django.db.migrations.operations import AddConstraint
from django.db.migrations.operations.fields import AddField, RemoveField
from django.db.migrations.operations.models import CreateModel, DeleteModel, RenameField
from django.db.migrations.operations.special import RunPython, RunSQL
from django.db.models import CharField, UniqueConstraint
from django_migration_guard.analyzer import analyze


class FakeMigration:
    def __init__(self, app_label, name, operations):
        self.app_label = app_label
        self.name = name
        self.operations = operations


def _run(operations):
    return analyze([FakeMigration("myapp", "0001_x", operations)])


def test_dmg005_not_null_without_default():
    field = CharField(max_length=10)
    field.null = False
    result = _run([AddField(model_name="book", name="title", field=field)])
    assert any(f.rule_id == "DMG005" for f in result.findings)
    assert result.error_count == 1


def test_dmg005_with_default_is_ok():
    field = CharField(max_length=10)
    field.null = False
    field.db_default = "x"
    result = _run([AddField(model_name="book", name="title", field=field)])
    assert not result.findings


def test_dmg002_remove_field():
    result = _run([RemoveField(model_name="book", name="old")])
    assert any(f.rule_id == "DMG002" for f in result.findings)
    assert result.error_count == 1


def test_dmg002_delete_model():
    result = _run([DeleteModel(name="Book")])
    assert any(f.rule_id == "DMG002" for f in result.findings)


def test_dmg003_rename_field():
    result = _run([RenameField(model_name="book", old_name="a", new_name="b")])
    assert any(f.rule_id == "DMG003" for f in result.findings)


def test_dmg007_runpython_without_reverse():
    result = _run([RunPython(code=lambda apps, schema_editor: None)])
    assert any(f.rule_id == "DMG007" for f in result.findings)
    assert result.warning_count == 1


def test_dmg007_runpython_with_reverse():
    result = _run(
        [
            RunPython(
                code=lambda apps, schema_editor: None,
                reverse_code=lambda apps, schema_editor: None,
            )
        ]
    )
    assert not any(f.rule_id == "DMG007" for f in result.findings)


def test_dmg007_run_sql_without_reverse():
    result = _run([RunSQL(sql="CREATE TABLE x ()", reverse_sql=None)])
    assert any(f.rule_id == "DMG007" for f in result.findings)


def test_dmg006_add_constraint_warning():
    result = _run(
        [
            AddConstraint(
                model_name="book",
                constraint=UniqueConstraint(fields=["title"], name="uniq_title"),
            )
        ]
    )
    assert any(f.rule_id == "DMG006" for f in result.findings)
    assert result.warning_count == 1


def test_skip_created_model():
    ops = [
        CreateModel(
            name="Book",
            fields=[("id", AutoFieldPlaceholder())],
            options={},
            bases=tuple(),
            managers=[],
        ),
        AddField(model_name="book", name="title", field=CharField(max_length=10)),
    ]
    # The AddField targets a model created in the same PR, so DMG005 is skipped.
    result = _run(ops)
    assert not any(f.rule_id == "DMG005" for f in result.findings)


class AutoFieldPlaceholder:
    null = False
