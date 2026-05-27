# OpenDesign

AI-assisted requirements management for Claude Code. Initialize and maintain a structured `opendesign/` directory with context-aware loading so AI reads only what it needs.

> OpenDesign keeps changing product requirements and AI coding agents in sync.

## Install

**Claude Code (recommended):**

```
/plugin install opendesign
```

**Without the plugin (fallback):**

Copy `.claude/skills/opendesign/` and `.claude/commands/opendesign/` into your project root.

**Codex:**

Ensure `.codex/agents/opendesign-*.toml` and `.codex/hooks.json` exist in your project root.

## Quick Start

```
/opendesign:init
/opendesign:discover
/opendesign:prd
```

Three commands and your `opendesign/` directory is ready to commit.

- **From an existing requirements document**: `import path/to/requirements.md` -- import REQs from `.txt`, `.md`, or `.markdown` files.

## Commands

| Command | Purpose | Read-only |
|---------|---------|-----------|
| `/opendesign:init` | Initialize the `opendesign/` directory structure | No |
| `/opendesign:discover` | Scan the project, identify modules, detect owners | No |
| `/opendesign:prd` | Generate REQ files and summary PRD | No |
| `/opendesign:review` | Review requirements for quality and consistency | Yes |
| `/opendesign:advise` | Evaluate proposed changes before committing | Yes |
| `/opendesign:change` | Record a change and auto-run impact analysis | No |
| `/opendesign:impact` | Analyze the impact radius of a change | Yes |
| `/opendesign:check` | AC coverage check (requirement-code drift) | Yes |
| `/opendesign:migrate` | Migrate old embedded REQ chapters to individual files | No |
| `/opendesign:import` | Import requirements from .txt/.md/.markdown files | No |

## Recommended Flow

```
init → discover → prd → review → advise → change → impact → check
```

`/opendesign:change` auto-triggers impact analysis after confirmation. Use `--skip-impact` to opt out.

`/opendesign:import` is a standalone entry point: provide a `.txt`, `.md`, or `.markdown` file and the AI extracts candidate REQs, clarifies ambiguities, and writes canonical REQ files after your confirmation. Unsupported formats (`.pdf`, `.docx`, `.pages`, images) are rejected with conversion guidance.

## Upgrading from v0.2

If your `opendesign/prd.md` still has embedded `### REQ-NNN` chapters:

```
/opendesign:migrate
```

This extracts each REQ into its own `requirements/REQ-NNN-<slug>.md` file with YAML frontmatter.

## Structure

```
opendesign/
├── index.yaml              # Module and requirement topology
├── prd.md                  # Summary view with REQ overview table
├── ownership.yaml          # Module → owner mapping
├── requirements/           # Canonical REQ files (one per requirement)
│   └── REQ-NNN-<slug>.md
├── modules/                # Module descriptions
└── changes/                # Change records
```

## Links

- [Release Notes](RELEASE.md)
- [Agent Instructions](AGENTS.md)
- [License](LICENSE)
