# Directory Structure

> How backend code is organized in this project.

---

## Overview

OpenDesign is a Python CLI tool with a plugin system. Code is organized into a flat package structure with `common/` shared modules and command-specific modules at the top level.

---

## Directory Layout

```
src/opendesign/
├── __init__.py
├── __main__.py          # Entry point for `python -m opendesign`
├── cli.py               # argparse CLI definition + command dispatch
├── common/              # Shared utilities (no business logic)
│   ├── __init__.py
│   ├── io.py            # read_json, write_json, read_yaml, write_yaml
│   ├── paths.py         # get_repo_root, resolve paths
│   ├── log.py           # Terminal output helpers (colors, formatting)
│   └── errors.py        # Custom exception classes
├── commands/            # One module per CLI command
│   ├── __init__.py
│   ├── init_cmd.py      # /opendesign:init
│   ├── discover_cmd.py  # /opendesign:discover
│   ├── change_cmd.py    # /opendesign:change
│   ├── impact_cmd.py    # /opendesign:impact
│   ├── context_cmd.py   # /opendesign:context
│   ├── review_cmd.py    # /opendesign:review
│   ├── advise_cmd.py    # /opendesign:advise
│   └── check_cmd.py     # /opendesign:check
├── models/              # Data models / dataclasses
│   ├── __init__.py
│   ├── requirement.py   # REQ model
│   ├── change.py        # ChangeRecord model
│   ├── module.py        # Module model
│   └── context.py       # ContextManifest model
├── generators/          # File generation logic
│   ├── __init__.py
│   ├── prd.py           # PRD generation
│   ├── index.py         # index.yaml generation
│   └── context.py       # context manifest generation
└── analyzers/           # Analysis logic
    ├── __init__.py
    ├── impact.py        # Impact analysis
    └── drift.py         # Requirement drift check
```

---

## Module Organization

- **`common/`** — pure utilities with zero business logic. Any module may import from `common/`.
- **`commands/`** — one file per CLI command. Each exposes a `run(args: argparse.Namespace) -> int` function. Commands may import from `models/`, `generators/`, and `analyzers/`, but never from each other.
- **`models/`** — dataclasses representing core domain objects. No I/O, no CLI logic. Models define `to_dict()` / `from_dict()` for serialization.
- **`generators/`** — produce files on disk. Depend on `models/` and `common/io`.
- **`analyzers/`** — read existing files and produce analysis results. Depend on `models/` and `common/io`.

---

## Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Modules / files | `snake_case` | `impact_cmd.py`, `requirement.py` |
| Packages | `snake_case`, short | `common`, `commands`, `models` |
| Classes | `PascalCase` | `ChangeRecord`, `ContextManifest` |
| Functions | `snake_case` | `run_init()`, `analyze_impact()` |
| Constants | `UPPER_SNAKE_CASE` | `DIR_WORKFLOW`, `FILE_TASK_JSON` |
| Private helpers | `_leading_underscore` | `_resolve_path()` |

---

## Examples

- `.trellis/scripts/common/` — real example of shared utility package with split-by-concern modules (`active_task.py`, `io.py`, `paths.py`, `log.py`, `task_store.py`)
- `.trellis/scripts/task.py` — real example of CLI script with argparse, command dispatch pattern, and `return int` exit codes
