---
name: migrate
description: "Project-local fallback for OpenDesign REQ migration. Extracts embedded ### REQ-NNN chapters from old-style prd.md and writes them as independent opendesign/requirements/REQ-NNN-<slug>.md files with YAML frontmatter. Rewrites prd.md as a summary view. Use when the plugin skill is unavailable."
---

# OpenDesign Migrate Fallback

Detect old-style embedded `### REQ-NNN` chapters in `opendesign/prd.md` and extract them into independent `opendesign/requirements/REQ-NNN-<slug>.md` files with YAML frontmatter + Markdown body. Rewrite `prd.md` as a summary view.

Output:

```text
opendesign/requirements/
├── REQ-001-<slug>.md
├── REQ-002-<slug>.md
└── ...
opendesign/prd.md  (rewritten as summary view)
opendesign/index.yaml  (updated -- requirements synced)
```

Rules:
- **Never migrate without user confirmation.** Present the plan and wait for explicit approval.
- Never overwrite an existing REQ file without user approval.
- Do not delete the old `prd.md` -- rewrite it in place as a summary view.
- Extract all REQ metadata (status, priority, module, description, acceptance criteria) from the old `prd.md` `### REQ-NNN` sections.
- Derive the slug from the REQ title using kebab-case.
- Preserve all REQ IDs exactly as they appear.
- The old `prd.md` is backed up as `opendesign/prd.md.bak` before rewriting (if user confirms).
- Detect whether `prd.md` already uses the new structure (no `### REQ-NNN` headings). If so, report "Nothing to migrate" and stop.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
ls opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY and PRD_EXISTS**: Proceed to Step 2.

**If READY but PRD_MISSING**: Report "No prd.md found. Nothing to migrate." Stop here.

---

## Step 2: Detect Old-Style PRD

### 2.1 Read prd.md

```bash
cat opendesign/prd.md
```

### 2.2 Check for Embedded REQ Chapters

Search for `### REQ-NNN` headings in the Requirements section:

```
Count of embedded REQ headings: <N>
```

**If N == 0**: Prd.md already uses the new summary-view structure (or has no REQs). Report:

```
No embedded REQ chapters found in prd.md.
This prd.md is already using the summary-view structure, or has no REQs yet.
Nothing to migrate.
```

Stop here.

**If N > 0**: Proceed to Step 3.

---

## Step 3: Extract REQ Data

For each `### REQ-NNN` heading found in the old `prd.md`, extract:

| Field | Source | Example |
|-------|--------|---------|
| `id` | The `REQ-NNN` heading itself | `REQ-001` |
| `title` | The text after `REQ-NNN` on the heading line | `User login flow` |
| `status` | The `**Status**` field value | `Draft` |
| `priority` | The `**Priority**` field value | `P0` |
| `module` | The `**Module**` field value | `auth` |
| `owner` | The `**Owner**` field value (if present) | `team-a` |
| `description` | The paragraph(s) between metadata and `**Acceptance Criteria**` | (multiline) |
| `acceptance_criteria` | The list under `**Acceptance Criteria**` | (bulleted list) |
| `depends_on` | Derived from context or `[]` if unknown | `[]` |
| `related_files` | Derived from acceptance criteria or `[]` if unknown | `[]` |

For any field not found in the old prd.md, use sensible defaults:
- `status`: `Draft`
- `priority`: `P3`
- `module`: `core`
- `depends_on`: `[]`
- `related_files`: `[]`
- `owner_override`: `null`
- `created`: today's date (since original creation date is not tracked in old format)
- `updated`: today's date

### 3.1 Derive Slug from Title

For each REQ title, derive a kebab-case slug:
- Convert to lowercase
- Replace spaces and punctuation with hyphens
- Collapse multiple hyphens into one
- Keep the slug readable and short (ideally 3-6 words)

Example: "User login with email and password" becomes `user-login-with-email-and-password`

### 3.2 Check for Existing REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ-NNN to be extracted, check if `opendesign/requirements/REQ-NNN-<slug>.md` (or any file starting with `REQ-NNN-`) already exists:

```bash
ls opendesign/requirements/REQ-NNN-*.md 2>/dev/null
```

If a file already exists for a given REQ-NNN, flag it for the confirmation step.

---

## Step 4: Present Migration Plan

Before writing any files, present the complete migration plan:

```
Migration Plan
===============

This will migrate <N> embedded REQ chapters from opendesign/prd.md
into independent files in opendesign/requirements/.

REQ files to create:
  ✓ opendesign/requirements/REQ-001-user-login-flow.md (from prd.md)
  ✓ opendesign/requirements/REQ-002-billing-integration.md (from prd.md)
  ※ opendesign/requirements/REQ-003-module-discovery.md (ALREADY EXISTS -- will skip)

prd.md will be:
  - Backed up as opendesign/prd.md.bak
  - Rewritten as a summary view (overview table, no embedded REQ text)

Changes:
  1. Create opendesign/requirements/REQ-NNN-<slug>.md files (N files)
  2. Backup opendesign/prd.md → opendesign/prd.md.bak
  3. Rewrite opendesign/prd.md as summary view
  4. Update opendesign/index.yaml (requirements section)
  5. Update opendesign/context/current.json (must_read paths)

Total: <N> new REQ files, 2 files modified, 1 backup created
```

Wait for user confirmation before writing.

---

## Step 5: Ensure Directories

```bash
mkdir -p opendesign/requirements
```

---

## Step 6: Write REQ Files

For each REQ to be migrated, create `opendesign/requirements/REQ-NNN-<slug>.md`:

```markdown
---
id: REQ-NNN
title: "<title>"
status: <Draft|Confirmed|In-Progress|Done|Deprecated>
priority: <P0|P1|P2|P3>
module: <module-name>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
depends_on: []
related_files: []
owner_override: null
---

# REQ-NNN: <title>

<description paragraph(s)>

## Acceptance Criteria

- <criterion 1>
- <criterion 2>
```

Rules:
- The YAML frontmatter is enclosed in `---` delimiters.
- All frontmatter fields are present, even if empty arrays.
- `owner_override` is always `null` (reserved for future use).
- The Markdown body starts with `# REQ-NNN: <title>` for readability.
- Check before creating each file:

```bash
test -f opendesign/requirements/REQ-NNN-<slug>.md && echo "EXISTS" || echo "NEW"
```

If `EXISTS`: Skip and note in the report. Do not overwrite unless the user explicitly approved it in Step 4.

If `NEW`: Create the file. Add to the `created` list.

---

## Step 7: Backup and Rewrite prd.md

### 7.1 Backup

```bash
cp opendesign/prd.md opendesign/prd.md.bak
```

### 7.2 Rewrite as Summary View

Rewrite `opendesign/prd.md` preserving the product-level content but replacing embedded REQ chapters with an overview table:

```markdown
# <Project Name> Product Requirements Document
Status: Draft
Updated: <YYYY-MM-DD>

## 1. Product Positioning
<preserved from original, or one-line value proposition>

## 2. Target Users
<preserved from original, or brief description>

## 3. Core Problem
<preserved from original, or brief description>

## 4. MVP Features
<preserved from original, or brief description>

## 5. REQ Overview

| REQ ID | Title | Status | Priority | Module |
|--------|-------|--------|----------|--------|
| REQ-NNN | <title> | <status> | <priority> | <module> |

Full requirement details are in `opendesign/requirements/REQ-NNN-<slug>.md`.

## 6. Module Overview

| Module | Description | Requirements | Dependencies |
|--------|-------------|-------------|--------------|
| <module-name> | <description> | REQ-NNN | <depends_on> |

## 7. Non-Functional Requirements
<preserved from original>

## 8. Out of Scope
<preserved from original>

## 9. Open Questions
<preserved from original>
```

Rules:
- Preserve all product-level sections (Product Positioning, Target Users, Core Problem, MVP Features, Non-Functional Requirements, Out of Scope, Open Questions) from the original `prd.md`.
- The `## 5. REQ Overview` section replaces the old `## Functional Requirements` section containing embedded REQ chapters.
- The overview table references REQ files by path (`opendesign/requirements/REQ-NNN-<slug>.md`).
- If the old `prd.md` has no module-level content, generate the `## 6. Module Overview` table from `index.yaml`.
- Do NOT write full REQ text into `prd.md` -- the canonical source is the REQ file.
- Keep `prd.md` focused: product context, REQ overview table, module overview table.

---

## Step 8: Update index.yaml

### 8.1 Sync Requirements

Read the current `index.yaml`:

```bash
cat opendesign/index.yaml
```

Ensure every migrated REQ has an entry in `index.yaml` `requirements`:

```yaml
requirements:
  - id: REQ-NNN
    title: "<from REQ file>"
    module: <module-name>
    status: <status>
    priority: <priority>
```

### 8.2 Update the updated Field

Set `updated` to today's date.

### 8.3 Write

Write the updated `opendesign/index.yaml`.

---

## Step 9: Update context/current.json (if exists)

If `opendesign/context/current.json` exists:

```bash
cat opendesign/context/current.json
```

Update `must_read`:
- Add each REQ file: `"opendesign/requirements/REQ-NNN-<slug>.md"`
- Keep `"opendesign/prd.md"` and `"opendesign/index.yaml"`

Example:
```json
{
  "must_read": [
    "opendesign/prd.md",
    "opendesign/index.yaml",
    "opendesign/requirements/REQ-001-<slug>.md",
    "opendesign/requirements/REQ-002-<slug>.md"
  ]
}
```

Preserve all other keys.

---

## Step 10: Report Result

```
OpenDesign migrate complete.

Created:
  opendesign/requirements/REQ-001-<slug>.md
  opendesign/requirements/REQ-002-<slug>.md

Skipped (already existed):
  opendesign/requirements/REQ-003-<slug>.md

Written:
  opendesign/prd.md (rewritten as summary view)

Backup:
  opendesign/prd.md.bak (original with embedded REQs)

Updated:
  opendesign/index.yaml (requirements synced)
  opendesign/context/current.json (must_read updated)

Next steps:
  1. Review each opendesign/requirements/REQ-NNN-<slug>.md for correctness
  2. Review opendesign/prd.md for completeness of the overview table
  3. Run /opendesign:review to verify consistency of the new structure
  4. Run /opendesign:prd to regenerate the summary view if needed
  5. Delete opendesign/prd.md.bak when satisfied with the migration
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `prd.md` missing | Report "Nothing to migrate. No prd.md found." Stop. |
| `prd.md` has no `### REQ-NNN` headings | Report "Nothing to migrate. prd.md already uses the new summary view." Stop. |
| `index.yaml` missing | Warn that index will be created fresh; proceed with migration |
| Some REQ files already exist | Skip existing files; note in report; let user decide whether to overwrite |
| REQ metadata missing in old prd.md | Use defaults: status=Draft, priority=P3, module=core |
| User declines migration | Stop; do nothing; remind user that migration is available when ready |

The key principle: **never migrate without user confirmation, preserve originals via backup, never overwrite existing REQ files without explicit approval**.

---

## Later Context Rules

After migration:

1. REQ files in `opendesign/requirements/REQ-NNN-<slug>.md` are the canonical source for each requirement.
2. `prd.md` is the summary view -- product context + REQ overview table.
3. `index.yaml` requirements list stays synchronized with REQ file frontmatter.
4. All commands (`prd`, `discover`, `change`, `review`, `advise`, `impact`, `context`) now read from REQ files.
5. The backup `prd.md.bak` can be deleted once the migration is verified.
