# Error Handling

> How errors are handled in this project.

---

## Overview

This is a CLI tool. Errors fall into two categories: **user-facing errors** (bad input, missing files, conflicting state) and **internal errors** (bugs, unexpected states). Each is handled differently.

---

## Error Types

```python
# common/errors.py

class OpenDesignError(Exception):
    """Base for all known error conditions."""
    exit_code: int = 1

class ConfigError(OpenDesignError):
    """Bad config, missing required fields."""
    exit_code = 2

class FileConflictError(OpenDesignError):
    """File already exists and --force not given."""
    exit_code = 3

class ValidationError(OpenDesignError):
    """Input data fails validation."""
    exit_code = 4

class InternalError(OpenDesignError):
    """Unexpected state — likely a bug."""
    exit_code = 5
```

---

## Error Handling Patterns

**Command functions return `int`** (exit code), never raise exceptions for user-facing errors:

```python
def cmd_init(args: argparse.Namespace) -> int:
    target = Path(args.target)
    if target.exists() and not args.force:
        print(colored(f"Error: {target} already exists. Use --force to overwrite.", Colors.RED))
        return 1
    # ... happy path ...
    return 0
```

**Internal errors raise exceptions** and are caught at the top-level dispatcher:

```python
# cli.py
def main() -> int:
    try:
        args = parser.parse_args()
        return args.func(args)
    except OpenDesignError as e:
        print(colored(f"Error: {e}", Colors.RED))
        return e.exit_code
    except Exception:
        import traceback
        traceback.print_exc()
        return 5
```

**Validation errors** are collected, not short-circuited:

```python
errors: list[str] = []
if not name:
    errors.append("name is required")
if not owner:
    errors.append("owner is required")
if errors:
    for e in errors:
        print(colored(f"  - {e}", Colors.RED))
    return 4
```

---

## CLI Output Conventions

- Errors go to **stderr** via `print(colored("Error: ...", Colors.RED))`.
- Warnings go to **stderr** via `print(colored("Warning: ...", Colors.YELLOW))`.
- Success messages go to **stdout** via `print(colored("✓ ...", Colors.GREEN))`.
- Never use `sys.exit()` inside command functions — return the exit code and let the dispatcher exit.

---

## Common Mistakes

- Calling `sys.exit()` deep in command code instead of returning an exit code.
- Raising generic `Exception` for user-recoverable conditions.
- Swallowing exceptions silently without logging.
- Printing error details without context (file path, value that failed).
