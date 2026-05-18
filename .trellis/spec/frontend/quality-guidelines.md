# Quality Guidelines

> Quality standards for the AI plugin/skill layer.

---

## Overview

Skills, commands, agents, and hooks are code — they need review, testing, and linting just like backend code. A broken hook can silently corrupt every AI session.

---

## Forbidden Patterns

| Pattern | Why |
|---------|-----|
| Hook scripts without error handling | A hook crash may break session startup for all users |
| Hardcoded paths outside `.trellis/` | Breaks portability across machines |
| Skill files with no frontmatter | AI cannot discover when to use them |
| Agent definitions without recursion guard | Causes infinite sub-agent dispatch loops |
| Reading from stdin in a loop | stdin is consumed once; subsequent reads return empty |
| `os.system()` or `subprocess(shell=True)` in hooks | Security risk; use `subprocess.run([...])` with list args |

---

## Required Patterns

| Pattern | Why |
|---------|-----|
| UTF-8 encoding for all file I/O | Project has Chinese content (task names, PRD) |
| `ensure_ascii=False` on all `json.dumps()` | Preserves non-ASCII characters |
| `flush=True` on hook stdout | Unflushed output is lost when the hook process exits |
| Timeout handling in hooks | Platform may kill hooks after a few seconds |
| Graceful degradation when files are missing | Hooks should not crash if `prd.md` or `index.md` is absent |

---

## Testing Requirements

### Hook Testing

- Test with sample stdin payloads (valid, empty, malformed).
- Test that output is valid JSON with correct structure.
- Test graceful handling of missing `.trellis/` directories.
- Test on all supported platforms (Claude, Codex, Gemini, Cursor, etc.).

### Skill Testing

- Verify YAML frontmatter parses correctly.
- Verify all referenced files and commands exist in the project.
- Verify skill content does not exceed platform context limits (~200 lines max for injected content).

---

## Review Checklist

- [ ] Hook scripts handle empty/malformed stdin without crashing.
- [ ] Hook output is valid JSON with `hookSpecificOutput` wrapper.
- [ ] Skill files have correct `name` and `description` frontmatter.
- [ ] Agent files include recursion guard.
- [ ] Codex agents disable `multi_agent` features.
- [ ] No hardcoded paths — use environment variables or resolve from script location.
- [ ] All `subprocess` calls use list arguments (no `shell=True`).
- [ ] UTF-8 encoding handles non-ASCII content.
- [ ] No committed debug `print()` calls in hook scripts.
