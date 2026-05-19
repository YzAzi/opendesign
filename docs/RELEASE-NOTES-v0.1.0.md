# OpenDesign v0.1.0 Release Notes

## Overview

OpenDesign v0.1.0 is the MVP release. It enables AI coding assistants to initialize and maintain a structured requirements directory (`opendesign/`) and load scoped requirements context before development.

## Features

- **/opendesign:init** -- Initialize opendesign/ directory with prd.md, index.yaml, and context/current.json
- **opendesign-context** -- Load scoped requirements context (must_read / may_need / do_not_read_by_default)
- **Claude Code Plugin** -- Installable plugin with skills and slash commands
- **Claude Code Fallback** -- Project-local skills for environments without plugin support
- **Codex Adapter** -- TOML agents, hooks, and AGENTS.md guidance
- **No-overwrite protection** -- Safe re-run, partial-missing repair
- **Context isolation** -- AI only loads must_read files, preventing context bloat

## Platform Support

| Platform | Status |
|----------|--------|
| Claude Code (Plugin) | Full |
| Claude Code (Fallback) | Full |
| Codex | Full |

## Known Limitations

- **Template language**: Implementation templates use English; Core Spec reference is in Chinese. Both are structurally identical.
- **MVP scope limited to init + context**: discover, change, impact, review, advise, and check commands are planned for future releases.
- **Trellis Bridge is beta**: While the full Trellis Bridge integration (Point A init detection, Point B context-loading detection, Point C post-dev context update hints) is implemented, it has not been exhaustively tested across all Trellis workflow scenarios.

## Next Iteration (v0.2.0)

- `/opendesign:discover` -- Requirements discovery from vague ideas
- `/opendesign:change` -- Structured requirement change records
- `/opendesign:impact` -- Impact analysis for requirement changes
- Atomic requirement files (REQ-NNN.md)
- Module-level requirement documents

## Installation

### Claude Code Plugin
```
/plugin install opendesign
```

### Claude Code Fallback
Copy `.claude/skills/opendesign/` and `.claude/commands/opendesign/` into your project.

### Codex
Ensure `.codex/agents/` and `.codex/hooks.json` are present in your project.
