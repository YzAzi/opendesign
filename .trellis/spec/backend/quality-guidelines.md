# Quality Guidelines

> Code quality standards for backend development.

---

## Overview

This project targets Python 3.10+. Quality is enforced through linting, type-checking, and testing.

---

## Tooling

| Tool | Purpose | Config |
|------|---------|--------|
| `ruff` | Linting + formatting | `pyproject.toml` |
| `mypy` | Static type checking | `pyproject.toml` (strict mode) |
| `pytest` | Testing | `pyproject.toml` |

---

## Forbidden Patterns

| Pattern | Why |
|---------|-----|
| `except Exception: pass` | Silently swallowing errors hides bugs |
| `sys.exit()` in library code | Library code should raise, not exit; only the CLI entry point exits |
| `print()` in library code | Library code should use `logging` or return values; `print` is for CLI commands only |
| `Any` type | Use `typing.Any` only when truly dynamic; prefer `object` or a Protocol |
| `# type: ignore` without comment | Always add `# type: ignore[error-code] # reason` |
| Relative imports | Always use absolute imports (`from opendesign.common import io`) |
| Mutable default args | Never `def f(items: list = [])` — use `None` + initialize inside |
| Bare `assert` in production | `assert` is stripped with `-O` flag; raise proper exceptions instead |

---

## Required Patterns

| Pattern | Why |
|---------|-----|
| `from __future__ import annotations` at top of every file | Enables forward references in type hints |
| Type hints on all public functions | Self-documenting API surface |
| `pathlib.Path` for all file paths | Cross-platform, cleaner API than `os.path` |
| `dataclass` for data objects | Less boilerplate than manual `__init__` |
| One class/focus per module | Each `.py` file in `commands/` handles exactly one command |

---

## Testing Requirements

- **New commands**: must have at least one integration test that runs the full command against a temp directory.
- **Generators**: test that output files match expected structure and content.
- **Analyzers**: test with fixture data (known input → expected output).
- **Utilities** (common/): test edge cases (empty input, missing files, invalid YAML).
- Tests live in `tests/` mirroring the source tree: `tests/commands/test_init_cmd.py`.

Run tests before committing:

```bash
pytest                    # all tests
pytest -x --tb=short      # fail-fast with concise tracebacks
```

---

## Code Review Checklist

- [ ] Type hints present and correct on all public functions.
- [ ] No `sys.exit()` outside the CLI entry point.
- [ ] File I/O uses `common/io.py` helpers, not inline `json.load()`.
- [ ] Error messages are actionable (include paths, values).
- [ ] No committed debug `print()` calls.
- [ ] New command has tests.
- [ ] Paths use `pathlib.Path`, not strings.
