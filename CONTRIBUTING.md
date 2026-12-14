# Contributing

Contributions are welcome.

## Development setup

1. Install Python 3.12+ and uv.
2. Clone the repository.
3. Run `uv sync --extra dev`.
4. Run checks with `uv run ruff check .` and `uv run pytest`.

## Guidelines

- Keep the comparison engine independent from the CLI and desktop UI.
- Add or update tests for behavior changes.
- Use type hints and clear error messages.
- Open an issue before making large or breaking changes.
