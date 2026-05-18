# Logging Guidelines

> How logging is done in this project.

---

## Overview

This project uses two output channels: **terminal output** (user-facing, colored, minimal) and **debug logging** (developer-facing, detailed, to stderr or file).

---

## Terminal Output

Use `common/log.py` helpers for all user-facing output:

```python
from common.log import Colors, colored

# Success
print(colored("✓ Directory created: opendesign/", Colors.GREEN))

# Info / progress
print(colored("Analyzing impact...", Colors.CYAN))

# Warning (non-fatal)
print(colored("Warning: index.yaml is stale. Run regenerate.", Colors.YELLOW))

# Error (fatal for this operation)
print(colored("Error: opendesign/ already exists. Use --force.", Colors.RED))
```

**Rules**:
- Use `✓` prefix for success confirmations.
- Include actionable detail (file paths, values) in messages.
- No emoji beyond `✓` and `✗`.

---

## Debug Logging

Use Python's `logging` module for debug/trace output. Configure at the CLI entry point:

```python
import logging

logger = logging.getLogger(__name__)

def _do_analysis(path: Path) -> dict:
    logger.debug("Reading index from %s", path)
    ...
```

**Log levels**:

| Level | When |
|-------|------|
| `DEBUG` | Detailed flow: file reads, parsed values, branch decisions |
| `INFO` | Major milestones: "PRD generated", "Impact analysis complete" |
| `WARNING` | Recoverable surprises: "index.yaml missing, regenerating" |
| `ERROR` | Operation failed: "Cannot write to opendesign/: permission denied" |

Enable with `--verbose` / `-v` flag (sets level to DEBUG). Default is WARNING.

---

## What NOT to Log

- **Secrets, tokens, API keys** — never. Not even at DEBUG level.
- **Full file contents** — log paths, not contents, unless the file is specifically the subject of a debug trace.
- **PII** — no email addresses, usernames, or personal data.
- **Stack traces to terminal** — only shown when `--verbose` is set; otherwise show a one-line error + hint to re-run with `--verbose`.

---

## Structured Logging

If output is meant for machine consumption (e.g., JSON output mode), use `--output json` flag:

```python
if args.output == "json":
    json.dump(result, sys.stdout, indent=2)
else:
    _print_human_readable(result)
```

---

## Common Mistakes

- Using `print()` for debug information that should use `logging`.
- Using `logging` for user-facing messages that should use `colored()`.
- Leaving debug `print()` calls committed in production code paths.
