---
name: opendesign-init
description: "Initialize the OpenDesign requirements directory in the user's project. Creates opendesign/prd.md, opendesign/index.yaml, opendesign/requirements/REQ-001-<slug>.md, and opendesign/context/current.json using Core Spec templates. Use when the user runs /opendesign:init or asks to set up OpenDesign requirements."
---

# OpenDesign Init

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
- If the directory and all needed files exist, stop and tell the user OpenDesign is already initialized.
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

Create a placeholder REQ file with YAML frontmatter + Markdown body. Slug derived from title using kebab-case. All frontmatter fields present. `owner_override: null`.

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

<Requirement description>

## Acceptance Criteria

1. <Criterion 1>
2. <Criterion 2>
```

Check before creating:
```bash
ls opendesign/requirements/REQ-001-*.md 2>/dev/null
```
Skip if a matching file already exists.

## Step 5: Create `opendesign/prd.md` When Missing

Create `prd.md` as a **summary view** (not embedded REQ chapters). Product context sections + REQ Overview table + Module Overview table.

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

## Step 6: Create `opendesign/index.yaml` When Missing

```yaml
version: "0.4.0"
updated: "<YYYY-MM-DD>"
modules: []
requirements: []
```

Populate with known modules and requirements if available.

## Step 7: Create `opendesign/context/current.json` When Missing

```json
{
  "version": "0.4.0",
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

`must_read` includes REQ files from `requirements/`.

## Step 8: Report Result

```
OpenDesign init complete.

Created:
  <files created in this run>

Skipped:
  <existing files left untouched>

Next steps:
  1. Review and fill in opendesign/prd.md
  2. Review and expand opendesign/requirements/REQ-001-<slug>.md
  3. Add modules and requirements to opendesign/index.yaml
  4. Before development, load context with opendesign-context
  5. Re-run /opendesign:init only for missing-file repair
```

If `.trellis/` exists:
```
  6. (Optional) Trellis detected:
     python3 ./.trellis/scripts/task.py create "<your task title>"
```

## Later Context Rules

1. Read `opendesign/index.yaml` first.
2. Then read `opendesign/context/current.json`.
3. Load only `must_read` by default.
4. Explain why before requesting files from `may_need`.
5. Never auto-load `do_not_read_by_default`.
6. Before coding, summarize the loaded REQ IDs, modules, and acceptance criteria.
7. REQ files in `opendesign/requirements/` are the canonical source for requirement text.
8. `prd.md` is the summary view.
