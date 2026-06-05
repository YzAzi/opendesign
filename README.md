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

## Live Demo

The standalone demo repository shows the full OpenDesign loop in GitHub:

- Repository: [YzAzi/opendesign-demo](https://github.com/YzAzi/opendesign-demo)
- Failing drift PR: `demo/drift-magic-link` -> `main`
- Passing fix PR: `demo/fix-magic-link` -> `demo/drift-magic-link`

The failing PR intentionally adds `REQ-002` for magic-link login without updating implementation code. OpenDesign Check should fail, publish a PR comment with partial AC coverage, and mention the auth owner.

The passing PR implements and tests magic-link login. OpenDesign Check should pass with all REQ-002 acceptance criteria covered.

If the GitHub PR page shows `This branch has no conflicts with the base branch`, that only means the branch can merge cleanly. The OpenDesign result is the `OpenDesign Check / Validate requirements and drift` status check. A drift demo is working correctly when that check is red on the failing PR and green on the fix PR.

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
- [GitHub Actions Integration](docs/integrations/github-actions.md)
- [Standalone Demo](https://github.com/YzAzi/opendesign-demo)

License is not specified in this repository yet.
