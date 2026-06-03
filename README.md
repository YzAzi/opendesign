# OpenDesign

[中文 README](README.zh-CN.md)

Requirement drift detection and scoped context control for AI coding agents.

OpenDesign keeps product requirements, code, tests, and AI coding agents in sync as the product changes. It creates a structured `opendesign/` directory in your repository, tracks requirements as stable REQ files, records changes, analyzes impact, and loads only the context an AI agent needs for the current task.

OpenDesign is not a visual design tool, a Jira replacement, or a one-shot PRD generator. It is a requirements control layer for teams building software with Claude Code, Codex, Trellis, and other AI-assisted development workflows.

## Why OpenDesign

AI coding agents work better when product intent is explicit, versioned, and scoped. OpenDesign focuses on the failure modes that show up after the first AI-generated implementation:

- Requirements live in chat history instead of Git.
- A product change lands, but the agent misses the affected code, tests, or owner.
- The agent reads too much context and follows stale or unrelated requirements.
- Acceptance criteria exist, but no one checks whether the implementation still matches them.

OpenDesign turns requirements into repository-native artifacts:

- `REQ-NNN` files are the canonical source for individual requirements.
- `changes/` records product changes and impact analysis.
- `index.yaml` maps requirements to modules, owners, code paths, and tests.
- `context/current.json` tells AI agents what to read, what may be relevant, and what to skip.
- `/opendesign:check` reports requirement-code drift against acceptance criteria.
- `scripts/opendesign_check.py` can run the same validation and drift report locally or in CI.

## Install

**Claude Code marketplace install:**

```
/plugin install opendesign
```

This only works after the plugin is published to a marketplace. If `opendesign` is not listed there yet, use a local plugin directory instead.

**Claude Code local plugin directory:**

```bash
claude --plugin-dir ./.claude-plugin
```

Run this from the repository root, or point `--plugin-dir` at a copied `.claude-plugin/` directory in another project.

**Without the plugin (fallback):**

Copy `.claude/skills/opendesign/` and `.claude/commands/opendesign/` into your project root.

**Codex:**

Copy `.codex/agents/opendesign-*.toml`, `.codex/hooks.json`, and the full `.codex/hooks/` directory into your project root. `hooks.json` calls the Python hook scripts in `.codex/hooks/`, so copying only the JSON file is not enough.

## Quick Start

For a new project:

```
/opendesign:init
/opendesign:discover
/opendesign:prd
@opendesign-context
```

Three commands initialize the requirements workspace. Before coding, run `@opendesign-context` to load only the in-scope REQs for the current task.

For the fastest value check, use an existing requirements document:

```
/opendesign:init
/opendesign:import docs/requirements.md
/opendesign:change "Change one requirement that should affect code and tests"
/opendesign:check
```

This path shows the core loop: import requirements, record a change, analyze impact, and check whether implementation still satisfies the latest acceptance criteria.

## Positioning

OpenDesign is closest to a requirements governance layer for AI coding agents.

| Category | What it does | OpenDesign difference |
|----------|--------------|-----------------------|
| Spec-driven development tools | Turn specs into plans, tasks, and implementation guidance | OpenDesign focuses on long-lived requirement files, change impact, scoped context, and drift checks after specs start changing |
| Product/project management tools | Track roadmap, issues, ownership, and delivery state | OpenDesign keeps requirements inside Git and makes them directly consumable by coding agents |
| AI coding assistants | Generate, edit, and review code | OpenDesign gives those assistants a smaller, current, requirement-aware context surface |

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

## Productization Status

OpenDesign v0.4 is usable as a local Claude Code / Codex requirements workflow. The repository now includes the first CI-ready building blocks for team adoption:

- `scripts/opendesign_check.py` for repeatable local and CI reports.
- `.github/workflows/opendesign-check.yml` as a GitHub Actions template.
- `.github/scripts/comment-opendesign-report.js` for stable PR comment publishing.
- GitHub owner mentions in PR comments from `opendesign/ownership.yaml` or `.github/CODEOWNERS`.
- `schemas/` for REQ frontmatter, `index.yaml`, and `context/current.json`.
- `docs/ci-pr-checks.md` for setup and evidence-quality guidance.
- `examples/sample-project/` as a minimal runnable demo.

Still planned:

- Optional GitHub issue creation for follow-up tasks.
- Optional Linear/Jira adapters for teams that want external task creation.
- A standalone public demo repository that shows the full change-impact-check loop.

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
- `.github/workflows/opendesign-check.yml`
- `.github/scripts/comment-opendesign-report.js`
- `scripts/opendesign_check.py`
- `schemas/`
- `examples/sample-project/`
- `README.md`
- `README.zh-CN.md`
- `docs/ci-pr-checks.md`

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
- [CI and PR Checks](docs/ci-pr-checks.md)

License is not specified in this repository yet.
