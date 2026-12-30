import re

import pytest

INDEX = 'models.Index(fields=["name"], name="name_idx")'
CHECK = 'models.CheckConstraint({kw}=models.Q(age__gt=0), name="age_gt_0")'


def check_kw():
    import django

    return "condition" if django.VERSION >= (5, 1) else "check"


def rule_ids(result):
    assert result.returncode in (0, 1), result.stderr
    return re.findall(r": (DMG\d+) ", result.stdout)


def alter(field, model="customer", name="name"):
    return f'migrations.AlterField("{model}", "{name}", {field})'


@pytest.mark.parametrize(
    "operation, expected",
    [
        (f'migrations.AddIndex("customer", {INDEX})', ["DMG001"]),
        ('migrations.RemoveField("customer", "age")', ["DMG002"]),
        ('migrations.DeleteModel("Order")', ["DMG002"]),
        ('migrations.RenameField("customer", "name", "title")', ["DMG003"]),
        ('migrations.RenameModel("Customer", "Client")', ["DMG003"]),
        (alter("models.BigIntegerField()", name="age"), ["DMG004"]),
        (alter("models.CharField(max_length=10)"), ["DMG004"]),
        (alter("models.CharField(max_length=100)"), []),
        (alter("models.TextField()"), []),
        (alter('models.CharField(max_length=50, help_text="h", default="a")'), []),
        (alter("models.DecimalField(max_digits=10, decimal_places=2)", "order", "total"), []),
        (
            alter("models.DecimalField(max_digits=8, decimal_places=3)", "order", "total"),
            ["DMG004"],
        ),
        (alter('models.ForeignKey("shop.customer", models.PROTECT)', "order", "customer"), []),
        ('migrations.AddField("customer", "email", models.EmailField(default=""))', ["DMG005"]),
        ('migrations.AddField("customer", "email", models.EmailField(null=True))', []),
        ('migrations.AddField("customer", "tags", models.ManyToManyField("shop.order"))', []),
        ("migrations.RunPython(lambda a, s: None)", ["DMG007"]),
        ("migrations.RunPython(lambda a, s: None, migrations.RunPython.noop)", []),
        ('migrations.RunSQL("SELECT 1")', ["DMG007"]),
        ('migrations.RunSQL("SELECT 1", migrations.RunSQL.noop)', []),
    ],
)
def test_operation(project, operation, expected):
    project.migration(operation)
    assert rule_ids(project.run()) == expected


@pytest.mark.skipif(__import__("django").VERSION < (5, 0), reason="db_default needs Django 5.0")
def test_db_default_is_safe(project):
    project.migration('migrations.AddField("customer", "n", models.IntegerField(db_default=0))')
    assert rule_ids(project.run()) == []


def test_concurrent_index(project):
    project.migration(f'AddIndexConcurrently("customer", {INDEX})', extra="atomic = False")
    assert rule_ids(project.run()) == []


def test_concurrent_index_in_transaction(project):
    project.migration(f'AddIndexConcurrently("customer", {INDEX})')
    assert rule_ids(project.run()) == ["DMG001"]


def test_constraints(project):
    constraint = CHECK.format(kw=check_kw())
    project.migration(f'migrations.AddConstraint("customer", {constraint})')
    result = project.run()
    assert rule_ids(result) == ["DMG006"]
    assert result.returncode == 0  # a warning does not fail by default


def test_constraint_not_valid_is_safe(project):
    project.migration(f'AddConstraintNotValid("customer", {CHECK.format(kw=check_kw())})')
    assert rule_ids(project.run()) == []


def test_new_table_is_skipped(project):
    project.migration(
        'migrations.CreateModel("Tag", [("id", models.BigAutoField(primary_key=True))])'
    )
    project.migration(
        'migrations.AddField("tag", "label", models.CharField(max_length=5, default=""))',
        'migrations.AddIndex("tag", models.Index(fields=["label"], name="label_idx"))',
        'migrations.RenameModel("Tag", "Label")',
        'migrations.RemoveField("label", "label")',
    )
    assert rule_ids(project.run()) == []


def test_recreating_a_table_still_reports_the_drop(project):
    project.migration(
        'migrations.DeleteModel("Order")',
        'migrations.CreateModel("Order", [("id", models.BigAutoField(primary_key=True))])',
    )
    assert rule_ids(project.run()) == ["DMG002"]


def test_rename_keeping_the_column_is_safe(project):
    project.migration(alter('models.CharField(max_length=50, db_column="name")'))
    project.migration('migrations.RenameField("customer", "name", "title")')
    assert rule_ids(project.run()) == []


def test_state_only_removal_is_safe(project):
    project.migration(
        "migrations.SeparateDatabaseAndState("
        'state_operations=[migrations.RemoveField("customer", "age")])'
    )
    assert rule_ids(project.run()) == []


def test_database_operations_are_checked(project):
    project.migration(
        "migrations.SeparateDatabaseAndState("
        'database_operations=[migrations.RemoveField("customer", "age")])'
    )
    assert rule_ids(project.run()) == ["DMG002"]
