# Contributing

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests && ruff format --check src tests
pytest
```

A new rule goes in `src/django_migration_guard/rules/`, is added to `REGISTRY` in
`rules/__init__.py`, and gets cases for both the risky and the safe form in
`tests/test_rules.py`.

## Releasing

1. Set `__version__` in `src/django_migration_guard/__init__.py` and update the changelog.
2. Push a `vX.Y.Z` tag. `release.yml` publishes to PyPI using
   [trusted publishing](https://docs.pypi.org/trusted-publishers/), which has to be set up
   once on PyPI (workflow `release.yml`, environment `pypi`).
3. Move the `v1` tag that users of the GitHub Action point to.

This repository also holds an Android app whose release workflow runs on every `v*` tag.
