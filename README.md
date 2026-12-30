# django-migration-guard

Catch dangerous Django migrations in the pull request, before they reach production.

A migration that runs instantly on a laptop can block writes on a large
production table, or break the old application code that is still running during
a rolling deploy. `django-migration-guard` reads the migrations a pull request
adds or changes and reports the risky operations with a safer alternative.

It needs no server and no database connection. The rules assume **PostgreSQL**.

## Install

```bash
pip install django-migration-guard
```

Requires Python 3.10+ and Django 4.2+. Install it into the same environment as
your project, because loading migrations imports your code.

## Usage

```bash
django-migration-guard check --base origin/main --settings mysite.settings
```

Run it from the directory that contains `manage.py`. It checks what is committed
between the point where your branch left `--base` and `HEAD`.

| Option | Meaning |
|--------|---------|
| `--base REF` | Ref to compare with (default `origin/main`) |
| `--settings MODULE` | Django settings (default `$DJANGO_SETTINGS_MODULE`) |
| `--ignore-rule ID` | Skip a rule, repeatable |
| `--exclude-app LABEL` | Skip an app, repeatable |
| `--fail-on error\|warning` | Lowest severity that fails the run |
| `--github-comment` | Post the findings on the pull request |

Exit codes: `0` clean, `1` findings at or above `fail_on`, `2` tool failure.

## Rules

| ID | Detects | Severity | Safer approach |
|----|---------|----------|----------------|
| DMG001 | `AddIndex` without concurrency | error | `AddIndexConcurrently` with `atomic = False` |
| DMG002 | `RemoveField` / `DeleteModel` | error | Stop using it in code first, drop it in a later release |
| DMG003 | `RenameField` / `RenameModel` | error | Add new, copy data, switch code, remove old |
| DMG004 | `AlterField` that changes the column type | error | New column plus backfill |
| DMG005 | New `NOT NULL` field without `db_default` | error | Add `db_default` or make it nullable first |
| DMG006 | `AddConstraint` on an existing table | warning | Add as `NOT VALID`, validate separately, or build the unique index concurrently |
| DMG007 | `RunPython` / `RunSQL` without a reverse | warning | Provide reverse code |

Tables created in the same pull request are skipped, since they are still empty.
In `SeparateDatabaseAndState` only the database operations are checked.

The release that finally drops an unused column is still reported as DMG002.
Once you have confirmed that nothing uses it, silence that migration.

## Configuration

In `pyproject.toml`, in the directory you run the command from:

```toml
[tool.django-migration-guard]
ignore_rules = ["DMG007"]
exclude_apps = ["legacy"]
fail_on = "error"
```

Silence rules for a single migration file with a comment anywhere in it:

```python
# dmg: ignore DMG002, DMG003
```

## GitHub Action

```yaml
name: migration-guard
on: pull_request
permissions:
  contents: read
  pull-requests: write
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - uses: MohammadaminAlbooyeh/django-migration-guard@v1
        with:
          settings: mysite.settings
```

Optional inputs: `base`, `working-directory`, `comment` (`"false"` to disable)
and `github-token`. The action keeps a single comment up to date across pushes.

## Limitations

- PostgreSQL only.
- It does not know table sizes, so a finding on a tiny table may be harmless.
- Only the operations listed above are checked. For example, an index created by
  `db_index=True` or a `ForeignKey`, or `SET NOT NULL` through `AlterField`, is
  not reported.
- Custom field types are compared by their `db_type`, or by class if that needs a
  real connection.
- Loading migrations imports your project code. Use the `pull_request` trigger,
  never `pull_request_target`.
- On pull requests from forks the token is read-only, so results appear only in
  the job log.

## Related tools

[django-migration-linter](https://github.com/3YOURMIND/django-migration-linter)
covers similar ground.

## License

MIT
