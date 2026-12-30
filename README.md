# django-migration-guard

Catch dangerous Django migrations in the pull request, before they reach production.

A migration that runs instantly on a laptop can block writes on a large production table,
or break the old application code that is still running during a rolling deploy.
`django-migration-guard` reads the migrations added or changed in a branch and reports the
risky operations together with a safer alternative. It needs no server and never connects
to a database.

## Usage

```bash
pip install django-migration-guard
django-migration-guard check --base origin/main --settings mysite.settings
```

Run it from the directory that holds `manage.py`. It compares the merge base of `--base`
with `HEAD`, so commit your migrations first.

Exit codes: `0` clean, `1` findings at the `fail_on` level, `2` tool failure
(add `--traceback` for details).

```
shop/migrations/0002_drop_age.py:9: DMG002 error: RemoveField drops customer.age
    safer: Stop using it in code first and drop it in a later release ...
Checked 1 migration(s): 1 error(s), 0 warning(s).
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

Optional inputs: `base`, `working-directory`, `github-token`. The action keeps one comment
on the pull request and updates it on each run.

## Rules (PostgreSQL)

| ID | Detects | Severity | Safer approach |
|----|---------|----------|----------------|
| DMG001 | `AddIndex` without concurrency, or a concurrent one in an atomic migration | error | `AddIndexConcurrently` with `atomic = False` |
| DMG002 | `RemoveField` / `DeleteModel` | error | Stop using it in code first, drop it in a later release |
| DMG003 | `RenameField` / `RenameModel` that renames in the database | error | Add new, copy data, switch code, remove old |
| DMG004 | `AlterField` that changes the column type | error | New column plus backfill |
| DMG005 | New `NOT NULL` field without `db_default` | error | Add `db_default` or make it nullable first |
| DMG006 | `AddConstraint` on an existing table | warning | `AddConstraintNotValid` then `ValidateConstraint`, or build the unique index concurrently |
| DMG007 | `RunPython` / `RunSQL` without a reverse | warning | Provide reverse code |

Not reported: operations on tables created by the same change; unmanaged and proxy models;
the `state_operations` of `SeparateDatabaseAndState`; squashes of migrations that are still
present; widening a `varchar`, turning it into `text`, or raising numeric precision.

## Configuration

In `pyproject.toml`, in the directory you run the command from:

```toml
[tool.django-migration-guard]
ignore_rules = ["DMG007"]
exclude_apps = ["legacy"]
fail_on = "error"        # or "warning"
```

Silence rules for one migration file with a comment: `# dmg: ignore DMG002`
(several: `# dmg: ignore DMG002, DMG003`).

## Limitations

- PostgreSQL only.
- It does not know table sizes, so a finding on a tiny table may be harmless.
- These are **not** detected yet: indexes created by `db_index`, `unique` or a new
  `ForeignKey`; `AlterField` from nullable to `NOT NULL`; `db_column` or `db_table`
  changes (`AlterModelTable`); and the contents of `RunSQL`.
- Loading migrations imports your project code. Use the `pull_request` trigger, never
  `pull_request_target`.
- On pull requests from forks the token is read-only, so results appear only in the job log.

## Related tools

[django-migration-linter](https://github.com/3YOURMIND/django-migration-linter) covers
similar ground.
