# State Management

> How AI session state is managed in this project.

---

## Overview

OpenDesign has no client-side state (no React, no Redux). "State" in this project means the context that AI coding agents receive at session start and during task execution. This context flows through three mechanisms: hook injection, JSONL manifests, and context manifest files.

---

## State Categories

| Category | Storage | Lifetime | Consumers |
|----------|---------|----------|-----------|
| **Session context** | `.trellis/.runtime/sessions/` | Per AI session window | Main agent, hooks |
| **Task context** | `.trellis/tasks/<task>/prd.md`, `implement.jsonl`, `check.jsonl` | Per task | Sub-agents (implement, check) |
| **Project guidelines** | `.trellis/spec/` | Permanent (Git-tracked) | All agents |
| **Workspace journal** | `.trellis/workspace/<dev>/journal-N.md` | Cross-session | Developer (manual review) |
| **OpenDesign context** | `opendesign/context/current.json` | Per active change | AI tools (Claude, Codex, Trellis) |

---

## Context Flow

```
SessionStart Hook
    │
    ├── Reads stdin (session identity, platform)
    ├── Resolves active task via resolve_active_task()
    ├── Injects:
    │   ├── <session-context> — project identity
    │   ├── <current-state> — developer, git, tasks
    │   ├── <workflow> — workflow.md Phase Index
    │   ├── <guidelines> — spec index paths
    │   └── <task-status> — current task + next action
    └── Outputs to stdout → injected into AI prompt

UserPromptSubmit Hook
    │
    ├── Reads stdin (user message + session state)
    ├── Injects <workflow-state> breadcrumb
    └── Guides AI to correct phase/step

Task Sub-Agent Dispatch
    │
    ├── Platform reads implement.jsonl / check.jsonl
    ├── Injects referenced spec files into sub-agent prompt
    └── Sub-agent has prd.md + specs without main session clutter
```

---

## OpenDesign Context Manifest

OpenDesign generates `opendesign/context/current.json` for AI tools:

```json
{
  "owner": "alice",
  "active_change": "opendesign/changes/CHG-2026-05-15-phone-login.md",
  "must_read": [
    "opendesign/prd.md",
    "opendesign/requirements/REQ-001-login.md"
  ],
  "may_need": [
    "opendesign/modules/user-profile.md"
  ],
  "do_not_read_by_default": [
    "opendesign/modules/billing.md"
  ]
}
```

**Rules**:
- `must_read` — files the AI must read before starting work.
- `may_need` — files to read only if cross-module impact is discovered.
- `do_not_read_by_default` — explicitly excluded to prevent context bloat.
- Manifest is generated per-owner or per-task, never "everything."

---

## When to Create a New Context Manifest

- After a change record is created (`/opendesign:change`).
- When ownership changes (new developer joins a module).
- When a Trellis task is about to be dispatched and needs scoped context.

---

## Common Mistakes

- Loading every requirement file into AI context — causes bloat and distraction.
- Not updating the context manifest after a change record is created.
- AI agents reading `opendesign/` files directly instead of going through the manifest.
