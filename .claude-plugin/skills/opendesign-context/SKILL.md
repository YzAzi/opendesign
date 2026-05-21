---
name: opendesign-context
description: "Load OpenDesign requirements context before starting development. Reads opendesign/index.yaml, opendesign/context/current.json, REQ files from opendesign/requirements/, and must_read files. Outputs a loaded-context summary showing the requirements, modules, and acceptance criteria in scope. Use before any coding task in a project with opendesign/."
---

# OpenDesign Context Loading

Load the minimal, scoped requirements context before starting development in a project that has an `opendesign/` directory.

The goal is to give AI exactly the context it needs -- no more, no less. The `index.yaml` provides a lightweight topology overview, and `context/current.json` scopes the file list to only what is relevant for the current task. The `must_read` / `may_need` / `do_not_read_by_default` mechanism prevents context bloat.

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init`. Stop.

---

## Step 2: Read the Lightweight Index

Read `opendesign/index.yaml` first. This file is lightweight -- it contains only mappings and summaries, never full requirement text (that lives in REQ files under `requirements/`).

Note: modules, dependency relationships, requirements (statuses, priorities), REQ-to-module assignments.

---

## Step 3: Read the Context Manifest

Read `opendesign/context/current.json`. Extract: owner, active_change, affected_requirements, affected_modules, must_read, may_need, do_not_read_by_default, suggested_tasks.

---

## Step 4: Load Only must_read Files

Read every file listed in `must_read`. These are the minimal set needed for the current task -- typically `opendesign/prd.md`, `opendesign/index.yaml`, and `opendesign/requirements/REQ-NNN-<slug>.md` for in-scope REQs.

**Core rule**: Only load files from `must_read`. Do NOT preload from `may_need` or `do_not_read_by_default`.

When reading REQ files (`opendesign/requirements/REQ-NNN-<slug>.md`):
- YAML frontmatter: `id`, `title`, `status`, `priority`, `module`, `depends_on`, `related_files`
- `# REQ-NNN: <title>` heading (authoritative requirement title)
- `## Acceptance Criteria` (testable standards)
- Description paragraphs

When reading `prd.md`:
- REQ Overview table
- Module Overview table
- Out of scope section
- Open questions

---

## Step 5: Output Loaded Context Summary

```
Loaded requirements context:

  Owner: <owner>
  Active change: <active_change or "none">

  In-scope requirements:
    - REQ-XXX: <title> (status: <status>, priority: <priority>, module: <module>)
      Source: opendesign/requirements/REQ-XXX-<slug>.md

  In-scope modules:
    - <module-name> (owners: <owner-list>)

  Key acceptance criteria:
    1. <criterion from REQ file>

  Loaded files:
    - opendesign/prd.md
    - opendesign/index.yaml
    - opendesign/requirements/REQ-XXX-<slug>.md

  Available but not loaded (may_need):
    - <file> -- load only if cross-module impact is discovered
```

---

## Step 6: Trellis Detection (if present)

Standard Trellis detection.

---

## Step 7: Confirm Scope Before Coding

Ask user to confirm before beginning development.

---

## Cross-Module Discovery (During Development)

Standard cross-module discovery rules.

---

## After Development: Context Update Check

Update REQ files in `opendesign/requirements/` (not prd.md chapters) for new/modified requirements. Update `prd.md` overview table. Update `index.yaml`. Update `context/current.json`.

---

## Reference: Core Spec Context Rules

1. **Read index first** -- `opendesign/index.yaml` always first.
2. **Then read context manifest** -- `opendesign/context/current.json`.
3. **Only load must_read** -- includes REQ files from `requirements/`.
4. **Cross-module discovery** -- explain before loading may_need files.
5. **Output context before coding**.
6. **Update after changes**.
7. **REQ files are canonical** -- `opendesign/requirements/REQ-NNN-<slug>.md` is authoritative for each requirement's text and acceptance criteria.
