# OpenDesign v0.1.0

**Released**: 2026-05-19

OpenDesign keeps changing product requirements and AI coding agents in sync.

## What's in v0.1.0

- **/opendesign:init** -- Initialize structured requirements directory in any project
- **opendesign-context** -- Scoped context loading (must_read / may_need / do_not_read_by_default)
- **Claude Code Plugin** -- Installable plugin with skills and slash commands
- **Claude Code Fallback** -- Project-local skills for environments without plugin support
- **Codex Adapter** -- TOML agents, hooks, and AGENTS.md integration
- **Trellis Bridge** -- Optional integration with Trellis task management (init detection, context-loading detection, post-dev context update hints)
- **No-overwrite protection** -- Safe re-run and partial-missing repair
- **40/40 validation PASS** -- Full E2E tested across Claude Plugin, Claude Fallback, and Codex paths

## Install

### Claude Code
```
/plugin install opendesign
```
Or copy `.claude/skills/opendesign/` and `.claude/commands/opendesign/` into your project.

### Codex
Ensure `.codex/agents/opendesign-*.toml` and `.codex/hooks.json` are present in your project. See `AGENTS.md` for usage.

## What's Next (v0.2.0)

- `/opendesign:discover` -- Requirements discovery from vague ideas
- `/opendesign:change` -- Structured change records
- `/opendesign:impact` -- Impact analysis for requirement changes
- Atomic requirement files, module-level documents, and more

[Full Release Notes](RELEASE-NOTES-v0.1.0.md)
