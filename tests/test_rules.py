from __future__ import annotations

import django
import pytest
from django.db import migrations, models
from django.db.migrations.state import ModelState, ProjectState

from django_migration_guard.analyzer import analyze


class FakeMigration:
    def __init__(self, operations, *, state=None, atomic=True, name="0001_x"):
        self.app_label = "shop"
        self.name = name
        self.operations = operations
        self.state = state
        self.atomic = atomic


def _rules(operations, **kwargs):
    result = analyze([FakeMigration(operations, **kwargs)])
    return [f.rule_id for f in result.findings]


def _state(value: models.Field, **options) -> ProjectState:
    state = ProjectState()
    state.add_model(
        ModelState("shop", "Tag", [("id", models.AutoField(primary_key=True))])
    )
    state.add_model(
        ModelState(
            "shop",
            "Item",
            [("id", models.BigAutoField(primary_key=True)), ("value", value)],
            options,
        )
    )
    return state


def _noop(apps, schema_editor):
    pass


INDEX = models.Index(fields=["value"], name="value_idx")
UNIQUE = models.UniqueConstraint(fields=["value"], name="uniq_value")


class AddIndexConcurrently(migrations.AddIndex):
    """Stands in for the postgres operation, which needs a database driver."""


class AddConstraintNotValid(migrations.AddConstraint):
    pass


@pytest.mark.parametrize(
    "operation, expected",
    [
        (migrations.AddIndex("item", INDEX), ["DMG001"]),
        (migrations.RemoveField("item", "value"), ["DMG002"]),
        (migrations.DeleteModel("Item"), ["DMG002"]),
        (migrations.RenameField("item", "value", "other"), ["DMG003"]),
        (migrations.RenameModel("Item", "Thing"), ["DMG003"]),
        (migrations.AddConstraint("item", UNIQUE), ["DMG006"]),
        (AddConstraintNotValid("item", UNIQUE), []),
        (migrations.RunPython(_noop), ["DMG007"]),
        (migrations.RunPython(_noop, migrations.RunPython.noop), []),
        (migrations.RunSQL("SELECT 1"), ["DMG007"]),
        (migrations.RunSQL("SELECT 1", migrations.RunSQL.noop), []),
        (migrations.AddField("item", "n", models.IntegerField(default=0)), ["DMG005"]),
        (migrations.AddField("item", "n", models.IntegerField(null=True)), []),
        (migrations.AddField("item", "n", models.ManyToManyField("shop.tag")), []),
    ],
)
def test_operations(operation, expected):
    assert _rules([operation]) == expected


@pytest.mark.skipif(django.VERSION < (5, 0), reason="db_default is new in 5.0")
def test_db_default_satisfies_dmg005():
    field = models.IntegerField(db_default=0)
    assert _rules([migrations.AddField("item", "n", field)]) == []


def test_concurrent_index_needs_non_atomic_migration():
    operation = AddIndexConcurrently("item", INDEX)
    assert _rules([operation], atomic=False) == []
    assert _rules([operation], atomic=True) == ["DMG001"]


@pytest.mark.parametrize(
    "old, new, risky",
    [
        (models.CharField(max_length=10), models.CharField(max_length=20), False),
        (models.CharField(max_length=20), models.CharField(max_length=10), True),
        (models.CharField(max_length=10), models.TextField(), False),
        (models.TextField(), models.CharField(max_length=10), True),
        (models.CharField(max_length=10), models.SlugField(max_length=10), False),
        (models.IntegerField(), models.BigIntegerField(), True),
        (models.IntegerField(), models.PositiveIntegerField(), False),
        (models.IntegerField(), models.IntegerField(null=True, help_text="x"), False),
        (
            models.DecimalField(max_digits=8, decimal_places=2),
            models.DecimalField(max_digits=10, decimal_places=2),
            False,
        ),
        (
            models.DecimalField(max_digits=8, decimal_places=2),
            models.DecimalField(max_digits=8, decimal_places=3),
            True,
        ),
        (models.IntegerField(), models.ForeignKey("shop.tag", models.CASCADE), False),
        (models.BigIntegerField(), models.ForeignKey("shop.tag", models.CASCADE), True),
    ],
)
def test_dmg004(old, new, risky):
    operation = migrations.AlterField("item", "value", new)
    assert _rules([operation], state=_state(old)) == (["DMG004"] if risky else [])


def test_new_tables_are_skipped():
    create = migrations.CreateModel(
        "Item", [("id", models.BigAutoField(primary_key=True))]
    )
    changes = [
        migrations.AddField("item", "n", models.IntegerField()),
        migrations.RenameModel("Item", "Thing"),
        migrations.AddIndex("thing", INDEX),
    ]
    first = FakeMigration([create])
    second = FakeMigration(changes, name="0002_y")
    assert analyze([first, second]).findings == []


def test_same_model_name_in_another_app_is_not_skipped():
    other = FakeMigration([migrations.CreateModel("Item", [])])
    other.app_label = "other"
    mine = FakeMigration([migrations.RemoveField("item", "value")])
    assert [f.rule_id for f in analyze([other, mine]).findings] == ["DMG002"]


def test_unmanaged_models_are_skipped():
    state = _state(models.IntegerField(), managed=False)
    assert _rules([migrations.DeleteModel("Item")], state=state) == []


def test_only_database_operations_count():
    state_only = migrations.SeparateDatabaseAndState(
        state_operations=[migrations.RemoveField("item", "value")]
    )
    assert _rules([state_only], state=_state(models.IntegerField())) == []
    database = migrations.SeparateDatabaseAndState(
        database_operations=[migrations.RemoveField("item", "value")]
    )
    assert _rules([database], state=_state(models.IntegerField())) == ["DMG002"]
