---
name: init
description: "Project-local fallback for OpenDesign init. Creates opendesign/prd.md, opendesign/index.yaml, opendesign/requirements/REQ-001-<slug>.md, and opendesign/context/current.json when the plugin skill is unavailable."
---

# OpenDesign Init Fallback

Create or repair only the MVP OpenDesign files:

```text
opendesign/
├── prd.md
├── index.yaml
├── requirements/
│   └── REQ-001-<slug>.md
└── context/current.json
```

Rules:
- Never overwrite an existing file unless the user explicitly approves it.
- If `opendesign/` already exists, only create missing files.
- Keep REQ IDs stable as `REQ-NNN`.
- Generate plain text files only.
- REQ files (in `requirements/`) are the canonical source for each requirement. prd.md is a summary view.

## Step 1: Inspect Existing State

```bash
test -d opendesign && echo "DIR_EXISTS" || echo "DIR_MISSING"
test -f opendesign/prd.md && echo "PRD_EXISTS" || echo "PRD_MISSING"
test -f opendesign/index.yaml && echo "INDEX_EXISTS" || echo "INDEX_MISSING"
test -d opendesign/requirements && echo "REQS_DIR_EXISTS" || echo "REQS_DIR_MISSING"
test -f opendesign/context/current.json && echo "CONTEXT_EXISTS" || echo "CONTEXT_MISSING"
```

Behavior:
- If the directory is missing, continue with a fresh init.
- If the directory and all four files/directories exist, stop and tell the user OpenDesign is already initialized.
- If the directory exists but some files are missing, ask whether to create only the missing files. Stop if the user declines.
- Keep `created` and `skipped` lists for the final summary.

## Step 2: Detect Defaults

1. Detect a likely project descriptor:
   ```bash
   ls package.json Cargo.toml go.mod pyproject.toml requirements.txt README.md 2>/dev/null | head -1
   ```
2. If `README.md` exists, read the first 20 lines for the project name or one-line description.
3. Detect the owner:
   ```bash
   git config user.name 2>/dev/null || printf '%s\n' "${USER:-developer}"
   ```
4. Detect Trellis:
   ```bash
   test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
   ```

## Step 3: Ensure Directories

```bash
mkdir -p opendesign/context
mkdir -p opendesign/requirements
```

## Step 4: Create `opendesign/requirements/REQ-001-<slug>.md` When Missing

Use the detected project context and any requirements the user already gave you. If requirements are still unknown, create a single placeholder REQ file with a reasonable slug.

```markdown
---
id: REQ-001
title: "<Requirement Title>"
status: Draft
priority: P0
module: core
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
depends_on: []
related_files: []
owner_override: null
---

# REQ-001: <Requirement Title>

<Requirement description. Describe the requirement in 2-4 sentences.>

## Acceptance Criteria

1. <Criterion 1>
2. <Criterion 2>
```

Rules:
- The YAML frontmatter is enclosed in `---` delimiters.
- All frontmatter fields must be present.
- `owner_override` is always `null` (reserved for future use).
- The slug is derived from the title using kebab-case.
- The Markdown body starts with `# REQ-NNN: <title>` for readability.
- `depends_on` and `related_files` start as empty arrays.
- Check before creating:

```bash
ls opendesign/requirements/REQ-001-*.md 2>/dev/null
```

If a file matching `REQ-001-*` already exists, skip. Only create if no `REQ-001-*` file exists.

## Step 5: Create `opendesign/prd.md` When Missing

Create `prd.md` as a **summary view** (not embedded REQ chapters). Use the detected project context and REQ data from the REQ file created in Step 4.

```markdown
# <Project Name> Product Requirements Document
Status: Draft
Updated: <YYYY-MM-DD>

## 1. Product Positioning
<One-line value proposition>

## 2. Target Users
<Primary and secondary users>

## 3. Core Problem
<User pain points>

## 4. MVP Features
<Scope overview>

## 5. REQ Overview

| REQ ID | Title | Status | Priority | Module |
|--------|-------|--------|----------|--------|
| REQ-001 | <title> | Draft | P0 | core |

Full requirement details are in `opendesign/requirements/REQ-001-<slug>.md`.

## 6. Module Overview

| Module | Description | Requirements | Dependencies |
|--------|-------------|-------------|--------------|
| core | Core project functionality | REQ-001 | None |

## 7. Non-Functional Requirements
<Performance, security, maintainability>

## 8. Out of Scope
<Non-goals>

## 9. Open Questions
<Unresolved items>
```

Rules:
- The `## 5. REQ Overview` section contains an overview table, not embedded REQ text.
- Each REQ row links to its canonical source file (`opendesign/requirements/REQ-NNN-<slug>.md`).
- The `## 6. Module Overview` section provides a summary of all modules.
- Product-level sections (Positioning, Target Users, Core Problem, MVP Features, Non-Functional Requirements, Out of Scope, Open Questions) are preserved.

## Step 6: Create `opendesign/index.yaml` When Missing

Start with this skeleton:

```yaml
version: "0.3.0"
updated: "<YYYY-MM-DD>"
modules: []
requirements: []
# changes: []
# decisions: []
```

If modules and requirements are already known, populate them:

```yaml
modules:
  - name: <module-name>
    description: "<summary>"
    owners: [<owner-id>]
    paths: [src/<module>/**]
    requirements: [REQ-001]
    depends_on: []
requirements:
  - id: REQ-001
    title: "<short title>"
    module: <module-name>
    status: Draft
    priority: P0
```

Rules:
- `modules[].name` must be kebab-case.
- Every requirement entry must match a REQ file in `opendesign/requirements/`.
- The `version` field starts at `"0.3.0"` for new init (reflecting atomic REQ file structure).

## Step 7: Create `opendesign/context/current.json` When Missing

```json
{
  "version": "0.3.0",
  "owner": "<inferred-owner>",
  "active_change": null,
  "affected_requirements": [],
  "affected_modules": [],
  "must_read": ["opendesign/prd.md", "opendesign/index.yaml", "opendesign/requirements/REQ-001-<slug>.md"],
  "may_need": [],
  "do_not_read_by_default": [],
  "suggested_tasks": []
}
```

Rules:
- Replace `<inferred-owner>` with the detected owner.
- `must_read` includes `opendesign/prd.md`, `opendesign/index.yaml`, and all REQ files in `requirements/`.
- Leave `active_change` as `null` for MVP.

## Step 8: Report Result

```text
OpenDesign init complete.

Created:
  <files created in this run>

Skipped:
  <existing files left untouched>

Next steps:
  1. Review and fill in opendesign/prd.md
  2. Review and expand opendesign/requirements/REQ-001-<slug>.md
  3. Add modules and requirements to opendesign/index.yaml
  4. Before development, load context with the fallback file .claude/skills/opendesign/context/SKILL.md
  5. Re-run /opendesign:init only for missing-file repair
```

If `.trellis/` exists, also suggest:

```text
  6. (Optional) Trellis detected:
     python3 ./.trellis/scripts/task.py create "<your task title>"
```

## Later Context Rules

1. Read `opendesign/index.yaml` first.
2. Then read `opendesign/context/current.json`.
3. Load only `must_read` by default -- this includes REQ files from `requirements/`.
4. Explain why before requesting files from `may_need`.
5. Never auto-load `do_not_read_by_default`.
6. Before coding, summarize the loaded REQ IDs, modules, and acceptance criteria.
7. REQ files in `opendesign/requirements/` are the canonical source for requirement text.
8. `prd.md` is the summary view -- product context and overview tables.
