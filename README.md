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

Copy `.codex/agents/opendesign-*.toml`, `.codex/hooks.json`, and the full `.codex/hooks/` directory into your project root. `hooks.json` calls the Python hook scripts in `.codex/hooks/`, so copying only the JSON file is not enough.

## Quick Start

```
/opendesign:init
/opendesign:discover
/opendesign:prd
@opendesign-context
```

Three commands initialize the requirements workspace. Before coding, run `@opendesign-context` to load only the in-scope REQs for the current task.

- **From an existing requirements document**: `/opendesign:import path/to/requirements.md` -- import REQs from `.txt`, `.md`, or `.markdown` files.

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

`@opendesign-context` is a skill trigger, not a slash command. Use it before development to load `opendesign/index.yaml`, `opendesign/context/current.json`, and only the `must_read` requirement files.

## Recommended Flow

```
init → discover → prd → @opendesign-context → review → advise → change → impact → check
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
├── context/
│   └── current.json        # AI context manifest (must_read / may_need / do_not_read_by_default)
├── ownership.yaml          # Module → owner mapping
├── requirements/           # Canonical REQ files (one per requirement)
│   └── REQ-NNN-<slug>.md
├── modules/                # Module descriptions
└── changes/                # Change records
```

## Publish to GitHub

If you want other people to clone this repository and use it with Codex, keep the project-level Codex files in Git:

- `AGENTS.md`
- `.codex/agents/`
- `.codex/hooks.json`
- `.codex/hooks/`
- `.codex/config.toml`
- `README.md`

If you also want Claude Code support, keep:

- `.claude-plugin/`
- `.claude/settings.json`
- `.claude/commands/`
- `.claude/skills/`

If you use Trellis and want to keep only the runtime-required project configuration, keep:

- `.trellis/.gitignore`
- `.trellis/.version`
- `.trellis/config.yaml`
- `.trellis/scripts/`
- `.trellis/spec/`
- `.trellis/workflow.md`

Do not publish local-only files such as:

- `.claude/settings.local.json`
- `.trellis/.developer`
- `.trellis/.current-task`
- `.trellis/.runtime/`
- `.trellis/.template-hashes.json`
- `.trellis/tasks/`
- `.trellis/workspace/`
- `__pycache__/` and `*.pyc`

## Use With Codex

Recommend that other users clone the repo instead of downloading a ZIP:

```bash
git clone https://github.com/<your-name>/<repo>.git
cd <repo>
```

Then they need to enable hooks in their own `~/.codex/config.toml` and trust the cloned project:

```toml
[features]
hooks = true

[projects."/absolute/path/to/the/repo"]
trust_level = "trusted"
```

After opening the repo in Codex, run `/hooks` once and approve the project hooks. Then the OpenDesign agents are available via:

- `@opendesign-init`
- `@opendesign-context`
- `@opendesign-discover`
- `@opendesign-prd`
- `@opendesign-review`
- `@opendesign-advise`
- `@opendesign-change`
- `@opendesign-impact`
- `@opendesign-check`
- `@opendesign-migrate`
- `@opendesign-import`

## Links

- [Release Notes](RELEASE.md)
- [Agent Instructions](AGENTS.md)

License is not specified in this repository yet.
