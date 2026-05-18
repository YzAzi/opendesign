# File-Based Storage Guidelines

> This project uses file-based storage (YAML, JSON, Markdown). There is no database.

---

## Overview

OpenDesign stores all data as files on disk under the `opendesign/` directory. Files are human-readable, Git-trackable, and diff-friendly. No ORM, no SQL, no migrations.

---

## File Formats

| Format | Use | Library |
|--------|-----|---------|
| **YAML** | Indexes, ownership, traceability, context manifests | `yaml` (PyYAML) |
| **JSON** | Context manifests, runtime artifacts | `json` (stdlib) |
| **Markdown** | PRD, product docs, requirements, change records, decisions | Raw text + frontmatter |

---

## I/O Patterns

Read and write through `common/io.py` helpers — never use `json.load()` / `yaml.dump()` directly in command or model code.

```python
# common/io.py
def read_json(path: Path) -> dict[str, Any]: ...
def write_json(path: Path, data: dict[str, Any]) -> None: ...
def read_yaml(path: Path) -> dict[str, Any]: ...
def write_yaml(path: Path, data: dict[str, Any]) -> None: ...
def read_markdown(path: Path) -> str: ...
def write_markdown(path: Path, content: str) -> None: ...
```

**Rules**:
- All paths are `pathlib.Path`, never strings.
- Writers create parent directories automatically if missing.
- Writers use atomic write (write to temp file, then rename) to avoid corruption.
- Readers throw `FileNotFoundError` for missing files; callers decide whether that's an error.

---

## File Organization

```
opendesign/
├── product.md           # Product vision, target users, core problem
├── prd.md               # Current-version full PRD
├── index.yaml           # Global index (module/owner/req mapping, no long-form content)
├── ownership.yaml        # Owner → module → path mappings
├── traceability.yaml     # REQ → module → code → test → task mappings
├── modules/             # One file per module (auth.md, billing.md, ...)
├── requirements/        # One file per requirement (REQ-001-*.md, ...)
├── changes/             # One file per change record (CHG-YYYY-MM-DD-*.md)
├── decisions/           # Architecture Decision Records (ADR-NNN-*.md)
└── context/             # AI-readable context manifests
    ├── current.json
    └── by-owner/
        └── {owner}.json
```

---

## Concurrency

File-based storage has no built-in concurrency control. Rules:
- **Single-writer assumption**: only one AI session or CLI invocation writes at a time.
- **Read-modify-write**: always re-read before writing if the file may have changed.
- **No locking**: if concurrent writes are needed later, use file-level advisory locks (`fcntl`).

---

## Common Mistakes

- Parsing YAML/JSON inline in command code instead of using `common/io.py` helpers.
- Using string paths instead of `pathlib.Path`.
- Forgetting to create parent directories before writing.
