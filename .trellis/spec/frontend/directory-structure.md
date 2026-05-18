# Directory Structure

> How AI plugin interfaces are organized in this project.

---

## Overview

OpenDesign has no web frontend. The "interface layer" is the AI plugin system: Claude Code skills/commands/hooks, Codex agents/hooks, and portable agent skills under `.agents/`. These define how AI coding tools interact with OpenDesign.

---

## Directory Layout

```
.claude/                         # Claude Code integration
├── settings.json                # Hook config, permissions
├── skills/                      # AI skills (loaded via Skill tool)
│   ├── <skill-name>/
│   │   └── SKILL.md             # Standard skill body
│   └── <namespace>/<skill-name>/
│       └── SKILL.md             # Optional namespaced fallback bundle
├── commands/                    # Slash commands (/trellis:continue, etc.)
│   └── <namespace>/
│       └── <command>.md         # Command body (markdown)
├── agents/                      # Sub-agent definitions
│   └── <agent-name>.md          # Agent instructions (frontmatter + markdown)
└── hooks/                       # Lifecycle hook scripts
    └── <hook-name>.py           # Python script

.codex/                          # Codex integration
├── config.toml                  # Project-scoped Codex config
├── hooks.json                   # Hook registration manifest
├── skills/                      # Codex skills (markdown)
│   └── <skill-name>/
│       └── SKILL.md
├── agents/                      # Codex sub-agents (TOML)
│   └── <agent-name>.toml
└── hooks/                       # Lifecycle hook scripts
    └── <hook-name>.py

.agents/skills/                  # Portable skills (platform-agnostic)
└── <skill-name>/
    └── SKILL.md

.gemini/                         # Gemini CLI integration
├── settings.json
├── skills/                      # (if applicable)
├── commands/                    # Slash commands (TOML)
│   └── <namespace>/
│       └── <command>.toml
├── agents/                      # Agent definitions
│   └── <agent-name>.md
└── hooks/
    └── <hook-name>.py
```

---

## Layer Responsibilities

| Directory | Purpose | Format |
|-----------|---------|--------|
| `skills/` | Reusable AI behavior guides loaded via Skill tool | Markdown + YAML frontmatter |
| `commands/` | User-invoked slash commands | Markdown (Claude) or TOML (Gemini) |
| `agents/` | Sub-agent definitions for task dispatch | Markdown (Claude/Gemini) or TOML (Codex) |
| `hooks/` | Lifecycle event handlers (SessionStart, etc.) | Python scripts |

---

## Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Skill directories | `kebab-case`; optional namespaced fallback under another `kebab-case` directory | `trellis-before-dev/`, `opendesign/init/` |
| Skill files | Always `SKILL.md` | `SKILL.md` |
| Command files | `kebab-case.md` | `continue.md`, `finish-work.md` |
| Agent files | `kebab-case.md` or `.toml` | `trellis-check.md` |
| Hook scripts | `kebab-case.py` | `session-start.py` |
| Namespaces | `kebab-case`, short | `trellis/` |

---

## Examples

- `.claude/skills/trellis-check/SKILL.md` — well-structured top-level skill with frontmatter, step-by-step workflow, and checklist
- `.claude/skills/opendesign/init/SKILL.md` — namespaced project-local fallback skill used when an installed plugin is unavailable
- `.claude/commands/trellis/continue.md` — slash command that loads context and routes to the correct workflow phase
- `.codex/agents/trellis-check.toml` — TOML-format agent with recursion guard and context-loading instructions
