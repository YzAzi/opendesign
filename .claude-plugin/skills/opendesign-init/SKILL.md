---
name: opendesign-init
description: "Initialize the OpenDesign requirements directory in the user's project. Creates opendesign/prd.md, opendesign/index.yaml, and opendesign/context/current.json using Core Spec templates. Use when the user runs /opendesign:init or asks to set up OpenDesign requirements."
---

# OpenDesign Init

Create or repair only the MVP OpenDesign files:

```text
opendesign/
├── prd.md
├── index.yaml
└── context/current.json
```

Rules:
- Never overwrite an existing file unless the user explicitly approves it.
- If `opendesign/` already exists, only create missing files.
- Keep REQ IDs stable as `REQ-NNN`.
- Generate plain text files only.

## Step 1: Inspect Existing State

```bash
test -d opendesign && echo "DIR_EXISTS" || echo "DIR_MISSING"
test -f opendesign/prd.md && echo "PRD_EXISTS" || echo "PRD_MISSING"
test -f opendesign/index.yaml && echo "INDEX_EXISTS" || echo "INDEX_MISSING"
test -f opendesign/context/current.json && echo "CONTEXT_EXISTS" || echo "CONTEXT_MISSING"
```

Behavior:
- If the directory is missing, continue with a fresh init.
- If the directory and all three files exist, stop and tell the user OpenDesign is already initialized.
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
```

## Step 4: Create `opendesign/prd.md` When Missing

Use the detected project context and any requirements the user already gave you. If requirements are still unknown, create a single placeholder REQ.

```markdown
# <Project Name> Product Requirements Document
Status: Draft
Updated: YYYY-MM-DD

## 1. Product Positioning
<One-line value proposition>

## 2. Target Users
<Primary and secondary users>

## 3. Core Problem
<User pain points>

## 4. MVP Features
<Scope overview>

## 5. Functional Requirements
### REQ-001 <Requirement Title>
**Priority**: P0 | P1 | P2 | P3
**Status**: Draft | Confirmed | In-Progress | Done
**Owner**: <owner>
**Module**: <module-name-or-core>
<Requirement description>
**Acceptance Criteria**:
1. <Criterion>
2. <Criterion>

## 6. Non-Functional Requirements
<Performance, security, maintainability>

## 7. Out of Scope
<Non-goals>

## 8. Open Questions
<Unresolved items>
```

Rules:
- Use only the MVP sections above unless the user asked for more.
- `### REQ-NNN` headings are the authoritative definitions.

## Step 5: Create `opendesign/index.yaml` When Missing

Start with this skeleton:

```yaml
version: "0.1.0"
updated: "YYYY-MM-DD"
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
- Every requirement entry must match a REQ heading in `prd.md`.

## Step 6: Create `opendesign/context/current.json` When Missing

```json
{
  "version": "0.1.0",
  "owner": "<inferred-owner>",
  "active_change": null,
  "affected_requirements": [],
  "affected_modules": [],
  "must_read": ["opendesign/prd.md", "opendesign/index.yaml"],
  "may_need": [],
  "do_not_read_by_default": [],
  "suggested_tasks": []
}
```

Rules:
- Replace `<inferred-owner>` with the detected owner.
- `must_read` must start with `opendesign/prd.md` and `opendesign/index.yaml`.
- Leave `active_change` as `null` for MVP.

## Step 7: Report Result

```text
OpenDesign init complete.

Created:
  <files created in this run>

Skipped:
  <existing files left untouched>

Next steps:
  1. Review and fill in opendesign/prd.md
  2. Add modules and requirements to opendesign/index.yaml
  3. Before development, load context with opendesign-context
  4. Re-run /opendesign:init only for missing-file repair
```

If `.trellis/` exists, also suggest:

```text
  5. (Optional) Trellis detected:
     python3 ./.trellis/scripts/task.py create "<your task title>"
```

## Later Context Rules

1. Read `opendesign/index.yaml` first.
2. Then read `opendesign/context/current.json`.
3. Load only `must_read` by default.
4. Explain why before requesting files from `may_need`.
5. Never auto-load `do_not_read_by_default`.
6. Before coding, summarize the loaded REQ IDs, modules, and acceptance criteria.
