<!-- TRELLIS:START -->
# Trellis Instructions

These instructions are for AI assistants working in this project.

This project is managed by Trellis. The working knowledge you need lives under `.trellis/`:

- `.trellis/workflow.md` — development phases, when to create tasks, skill routing
- `.trellis/spec/` — package- and layer-scoped coding guidelines (read before writing code in a given layer)
- `.trellis/workspace/` — per-developer journals and session traces
- `.trellis/tasks/` — active and archived tasks (PRDs, research, jsonl context)

If a Trellis command is available on your platform (e.g. `/trellis:finish-work`, `/trellis:continue`), prefer it over manual steps. Not every platform exposes every command.

If you're using Codex or another agent-capable tool, additional project-scoped helpers may live in:
- `.agents/skills/` — reusable Trellis skills
- `.codex/agents/` — optional custom subagents

Managed by Trellis. Edits outside this block are preserved; edits inside may be overwritten by a future `trellis update`.

<!-- TRELLIS:END -->

<!-- OPENDESIGN:START -->
# OpenDesign Instructions

OpenDesign is a requirements context layer for AI coding assistants. It creates an `opendesign/` directory with a lightweight index (`index.yaml`), a requirements document (`prd.md`), and a context manifest (`context/current.json`) that tells AI which files to read and which to skip.

## Quick Start

- **Initialize**: Run `@opendesign-init` to create `opendesign/prd.md`, `opendesign/index.yaml`, and `opendesign/context/current.json` in your project root.
- **Load context**: Run `@opendesign-context` before starting any development task. It reads the index and context manifest and loads only the `must_read` files.

## Key Rules

1. **Index first** — Always read `opendesign/index.yaml` before any other OpenDesign file. It is lightweight and shows the module/requirement topology.
2. **Context second** — Read `opendesign/context/current.json` to scope the file list for the current task.
3. **Only must_read** — Load only files listed in `must_read`. Do not preload `may_need` or `do_not_read_by_default`.
4. **Output before coding** — Summarize the loaded REQ IDs, modules, and acceptance criteria before writing any code.

## Agents

- `.codex/agents/opendesign-init.toml` — Initializes the `opendesign/` directory with the three MVP files.
- `.codex/agents/opendesign-context.toml` — Loads scoped requirements context before development.
- `.codex/agents/opendesign-discover.toml` — Scans the project tree and proposes module boundaries plus owner candidates.
- `.codex/agents/opendesign-prd.toml` — Generates or updates canonical REQ files and the PRD summary view.
- `.codex/agents/opendesign-review.toml` — Audits requirement quality, consistency, and completeness.
- `.codex/agents/opendesign-advise.toml` — Evaluates proposed requirement changes before writing.
- `.codex/agents/opendesign-change.toml` — Records requirement changes and updates affected OpenDesign files.
- `.codex/agents/opendesign-impact.toml` — Analyzes direct and cascading impact for a change.
- `.codex/agents/opendesign-migrate.toml` — Migrates old embedded REQ chapters to standalone REQ files.
- `.codex/agents/opendesign-check.toml` — Checks acceptance-criteria coverage against the codebase.
- `.codex/agents/opendesign-import.toml` — Imports requirements from `.txt` / `.md` / `.markdown` source documents.

Managed by OpenDesign. Edits outside this block are preserved; edits inside may be overwritten by a future OpenDesign update.

<!-- OPENDESIGN:END -->
