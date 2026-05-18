# Type Safety

> Schema and validation patterns for this project's interface layer.

---

## Overview

OpenDesign's interface layer does not use TypeScript. Type safety comes from structured file formats with explicit schemas, validation at I/O boundaries, and consistent serialization patterns.

---

## Schema-Governed Formats

| Format | Schema Location | Validation |
|--------|----------------|------------|
| `task.json` | `.trellis/spec/cli/backend/task-json-schema.md` | `task.py validate` |
| `implement.jsonl` / `check.jsonl` | Implicit: `{"file": "<path>", "reason": "<text>"}` | `task.py validate` |
| `ownership.yaml` | PRD §7.4 | YAML parse + field check |
| `traceability.yaml` | PRD §7.4 | YAML parse + field check |
| `index.yaml` | PRD §7.4 | YAML parse + field check |
| `context/current.json` | PRD §7.4 | JSON parse + field check |

---

## Validation Pattern

Validate at system boundaries — file read, CLI input, hook stdin:

```python
def read_json(path: Path) -> dict[str, Any]:
    """Read and parse JSON. Raises ValidationError on malformed data."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValidationError(f"Invalid JSON in {path}: {e}")
    if not isinstance(data, dict):
        raise ValidationError(f"Expected JSON object in {path}, got {type(data).__name__}")
    return data
```

**Rules**:
- Validate on read, not on write — trust internal code, validate external data.
- Use `ValidationError` (not `assert` or generic `Exception`) for schema violations.
- Include the file path in every validation error message.
- JSONL files: validate each line independently; skip (don't crash on) malformed lines outside curated entries.

---

## YAML Frontmatter

Skills and agents use YAML frontmatter delimited by `---`:

```yaml
---
name: trellis-check
description: "Comprehensive quality verification..."
---
```

**Required fields vary by type**:
- Skill: `name`, `description`
- Claude agent: `name`, `description`
- Codex agent (TOML): `name`, `description`, `sandbox_mode`, `developer_instructions`

---

## Common Mistakes

- Writing `null` or missing fields without documenting that they're optional.
- Using stringly-typed values where enums or constrained types are needed (e.g., `status: "done"` vs `status: "completed"`).
- Not validating JSONL files before sub-agents consume them — causes silent context loss.
