# Hook Guidelines

> How lifecycle hooks work in this project.

---

## Overview

Hooks are Python scripts triggered by platform lifecycle events (SessionStart, UserPromptSubmit, PreToolUse, etc.). They read JSON from stdin, perform logic, and output results. OpenDesign uses hooks for context injection, workflow state management, and session initialization.

---

## Hook Registration

### Claude Code

Registered in `.claude/settings.json` under `hooks`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup",
        "command": "python3 .claude/hooks/session-start.py"
      }
    ]
  }
}
```

### Codex

Registered in `.codex/hooks.json`:

```json
{
  "hooks": [
    {
      "event": "SessionStart",
      "command": "python3 .codex/hooks/session-start.py"
    }
  ]
}
```

---

## Hook Script Pattern

All hook scripts follow this pattern:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hook description."""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main():
    # 1. Read stdin
    try:
        hook_input = json.loads(sys.stdin.read())
        if not isinstance(hook_input, dict):
            hook_input = {}
    except (json.JSONDecodeError, ValueError):
        hook_input = {}

    # 2. Perform logic
    # ...

    # 3. Output result
    result = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "<output string>",
        }
    }
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
```

**Rules**:
- Always use `#!/usr/bin/env python3` shebang.
- Always use `from __future__ import annotations`.
- Read stdin exactly once with `json.loads(sys.stdin.read())`.
- Handle `JSONDecodeError` and non-dict input gracefully.
- Output JSON to stdout with `ensure_ascii=False` and `flush=True`.
- Exit with `sys.exit(0)` on success, non-zero on failure.
- Timeout-sensitive: hook execution may be killed after a few seconds.

---

## Environment Detection

Hooks detect which platform they're running on:

```python
def _detect_platform(input_data: dict) -> str | None:
    env_map = {
        "CLAUDE_PROJECT_DIR": "claude",
        "CURSOR_PROJECT_DIR": "cursor",
        "CODEBUDDY_PROJECT_DIR": "codebuddy",
        "GEMINI_PROJECT_DIR": "gemini",
        # ...
    }
    for env_name, platform in env_map.items():
        if os.environ.get(env_name):
            return platform
    return None
```

---

## Hook Output Format

All hooks output JSON with this structure:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "<EventName>",
    "additionalContext": "<string injected into session context>"
  }
}
```

- `hookEventName` — must match the event that triggered the hook.
- `additionalContext` — arbitrary string; supports custom XML tags for structured injection.

---

## Forbidden Patterns

| Pattern | Why |
|---------|-----|
| Writing to files outside `.trellis/` | Hooks should not modify project code |
| Network calls | Hooks must be fast and offline |
| `input()` or interactive prompts | Hooks run non-interactively |
| Long-running operations | Hooks are killed after timeout |
| Importing heavy libraries | Increases startup time per session |

---

## Common Mistakes

- Forgetting `flush=True` on stdout — output may be buffered and lost.
- Reading stdin multiple times — it's consumed on first read.
- Not handling the case where stdin is empty or invalid JSON.
- Assuming the working directory is the project root — use `CLAUDE_PROJECT_DIR` or resolve from the script path.
