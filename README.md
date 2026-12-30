# django-migration-guard

Catch dangerous Django migrations in the pull request, before they reach production.

## Install

```bash
pip install django-migration-guard
```

## Usage

```bash
django-migration-guard check --base origin/main --settings mysite.settings
```

Exit codes: `0` clean, `1` errors found, `2` tool failure.

## Rules

| ID | Detects | Severity |
|----|---------|----------|
| DMG001 | `AddIndex` without concurrency | error |
| DMG002 | `RemoveField` / `DeleteModel` | error |
| DMG003 | `RenameField` / `RenameModel` | error |
| DMG004 | `AlterField` that changes the column type | error |
| DMG005 | New `NOT NULL` field without `db_default` | error |
| DMG006 | `AddConstraint` on an existing table | warning |
| DMG007 | `RunPython` / `RunSQL` without a reverse | warning |

## Configuration

```toml
[tool.django-migration-guard]
ignore_rules = ["DMG007"]
exclude_apps = ["legacy"]
fail_on = "error"
```

## GitHub Action

Use the composite action in `.github/workflows`:

```yaml
- uses: MohammadaminAlbooyeh/django-migration-guard@v1
  with:
    settings: mysite.settings
```

## License

MIT
