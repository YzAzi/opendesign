# Component Guidelines

> How skills, commands, and agents are structured in this project.

---

## Overview

Skills, commands, and agents are the "components" of the AI plugin layer. Each is a Markdown (or TOML) file that defines AI behavior. They follow consistent frontmatter and body conventions.

---

## Skill Structure

Most skills are a single directory containing exactly one `SKILL.md`:

```
.claude/skills/<skill-name>/
└── SKILL.md
```

Project-local fallback integrations may use one namespace level when they need to group related skills:

```
.claude/skills/<namespace>/<skill-name>/
└── SKILL.md
```

**SKILL.md format**:

```markdown
---
name: <skill-name>
description: "<one-line summary of when to use this skill>"
---

# <Human-Readable Title>

<Brief overview of what this skill does.>

---

## Step 1: <Action>

<Instructions, bash commands, checklists.>

## Step 2: <Action>

...
```

**Rules**:
- Frontmatter MUST have `name` and `description` fields.
- `name` matches the leaf directory name.
- `description` is a single sentence; used by AI to decide when to invoke the skill.
- Body uses `## Step N:` headings for sequential workflows.
- Bash commands go in ` ```bash ` fenced code blocks.
- Checklists use `- [ ]` markdown.

---

## Command Structure

Slash commands are flat Markdown files:

```
.claude/commands/<namespace>/<command>.md
```

**Format**:

```markdown
# <Human-Readable Title>

<Brief description of what this command does.>

---

## Step 1: <Action>

...
```

**Rules**:
- No YAML frontmatter required (commands are invoked explicitly by the user).
- Namespace groups related commands (e.g., `trellis/`).
- Command file name = slash command name (`continue.md` → `/trellis:continue`).

---

## Agent Structure

### Claude / Gemini agents (Markdown)

```markdown
---
name: <agent-name>
description: <one-line summary>
---

<Full agent instructions in markdown.>
```

### Codex agents (TOML)

```toml
name = "<agent-name>"
description = "<one-line summary>"
sandbox_mode = "workspace-write"

developer_instructions = """
<Full agent instructions in markdown.>
"""

[features]
multi_agent = false

[features.multi_agent_v2]
enabled = false
```

**Rules**:
- Codex agents MUST disable `multi_agent` and `multi_agent_v2` to prevent recursion.
- All agents MUST include a recursion guard: "You are already the dispatched sub-agent — do NOT spawn another."
- Agent instructions should be self-contained: the agent may not have access to the full project context.

---

## Cross-Platform Equivalents

| Concept | Claude Code | Codex | Gemini |
|---------|------------|-------|--------|
| Skill | `.claude/skills/*/SKILL.md` or `.claude/skills/<namespace>/*/SKILL.md` for local fallback bundles | `.codex/skills/*/SKILL.md` | N/A |
| Command | `.claude/commands/*/` | N/A | `.gemini/commands/*/` |
| Agent | `.claude/agents/*.md` | `.codex/agents/*.toml` | `.gemini/agents/*.md` |
| Hook | `.claude/hooks/*.py` | `.codex/hooks/*.py` | `.gemini/hooks/*.py` |
| Portable skill | `.agents/skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` |

---

## Common Mistakes

- Forgetting YAML frontmatter on skill files (AI won't know when to use them).
- Putting `---` inside the body without escaping — breaks frontmatter parsing.
- Codex agents that don't disable multi_agent features — causes recursive dispatch.
- Agent instructions that assume access to the main session's context — agents start fresh.
