from django_migration_guard.git import is_migration_file

REMOVE = 'migrations.RemoveField("customer", "age")'


def test_is_migration_file():
    assert is_migration_file("apps/shop/migrations/0002_x.py")
    assert is_migration_file("migrations/0002_x.py")
    assert not is_migration_file("shop/migrations/__init__.py")
    assert not is_migration_file("shop/models.py")


def test_only_changed_migrations_are_checked(project):
    project.migration(REMOVE)
    project.commit()
    project.git("checkout", "-q", "main")
    project.git("merge", "-q", "feature")
    project.git("checkout", "-qb", "next")
    project.migration('migrations.AddField("customer", "x", models.IntegerField(null=True))')
    result = project.run()
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Checked 1 migration(s): 0 error(s)" in result.stdout


def test_modified_migration_is_not_treated_as_new(project):
    path = project.root / "shop/migrations/0001_initial.py"
    text = path.read_text().rstrip().removesuffix("]").rstrip()
    path.write_text(f"{text}\n        {REMOVE},\n    ]\n")
    assert "DMG002" in project.run().stdout


def test_unknown_app_is_reported(project):
    (project.root / "other/migrations").mkdir(parents=True)
    project.write("other/migrations/0001_initial.py", "")
    result = project.run()
    assert "not checked" in result.stdout
    assert result.returncode == 0


def test_squash_of_existing_migrations_is_skipped(project):
    source = (project.root / "shop/migrations/0001_initial.py").read_text()
    squash = source.replace(
        "initial = True", 'initial = True\n    replaces = [("shop", "0001_initial")]'
    ).replace("operations = [", f"operations = [\n        {REMOVE},", 1)
    project.write("shop/migrations/0001_squashed.py", squash)
    result = project.run()
    assert result.returncode == 0, result.stdout + result.stderr
