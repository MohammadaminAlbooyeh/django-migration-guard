# Contributing

Contributions are welcome. Please open an issue or pull request.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check src tests
ruff format --check src tests
mypy src
```

## License

MIT
