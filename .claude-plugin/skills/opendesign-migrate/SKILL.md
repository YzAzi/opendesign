---
name: opendesign-migrate
description: "Extract embedded ### REQ-NNN chapters from old-style opendesign/prd.md and write them as independent opendesign/requirements/REQ-NNN-<slug>.md files with YAML frontmatter. Rewrites prd.md as a summary view. Use when the user runs /opendesign:migrate or asks to migrate REQ files."
---

# OpenDesign Migrate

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

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first. Stop here.

**If READY and PRD_EXISTS**: Proceed to Step 2.

**If READY but PRD_MISSING**: Report "No prd.md found. Nothing to migrate." Stop here.

---

## Step 2: Detect Old-Style PRD

### 2.1 Read prd.md

```bash
cat opendesign/prd.md
```

### 2.2 Check for Embedded REQ Chapters

Search for `### REQ-NNN` headings in the Requirements section. If none found: "No embedded REQ chapters found in prd.md. This prd.md is already using the summary-view structure. Nothing to migrate." Stop here.

If embedded REQs found, proceed to Step 3.

---

## Step 3: Extract REQ Data

For each `### REQ-NNN` heading found, extract: id, title, status, priority, module, owner, description, acceptance criteria. Derive slug from title using kebab-case.

Default values for missing fields: `status: Draft`, `priority: P3`, `module: core`, `depends_on: []`, `related_files: []`, `owner_override: null`, `created: <today>`, `updated: <today>`.

Check for existing REQ files:

```bash
ls opendesign/requirements/REQ-NNN-*.md 2>/dev/null
```

---

## Step 4: Present Migration Plan

```
Migration Plan
===============

This will migrate <N> embedded REQ chapters from opendesign/prd.md
into independent files in opendesign/requirements/.

REQ files to create:
  ✓ opendesign/requirements/REQ-001-user-login-flow.md (from prd.md)
  ※ opendesign/requirements/REQ-003-module-discovery.md (ALREADY EXISTS -- will skip)

prd.md will be:
  - Backed up as opendesign/prd.md.bak
  - Rewritten as a summary view (overview table, no embedded REQ text)

Changes:
  1. Create opendesign/requirements/REQ-NNN-<slug>.md files (N files)
  2. Backup opendesign/prd.md -> opendesign/prd.md.bak
  3. Rewrite opendesign/prd.md as summary view
  4. Update opendesign/index.yaml (requirements section)
  5. Update opendesign/context/current.json (must_read paths)
```

Wait for user confirmation.

---

## Step 5: Ensure Directories

```bash
mkdir -p opendesign/requirements
```

---

## Step 6: Write REQ Files

For each REQ, create `opendesign/requirements/REQ-NNN-<slug>.md` with YAML frontmatter + Markdown body:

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

Skip if file already exists; do not overwrite without explicit approval.

---

## Step 7: Backup and Rewrite prd.md

```bash
cp opendesign/prd.md opendesign/prd.md.bak
```

Rewrite as summary view: product context sections preserved, `## REQ Overview` table replaces embedded REQ chapters, `## Module Overview` table from index.yaml. Do NOT write full REQ text.

---

## Step 8: Update index.yaml

Sync requirements list with newly created REQ files. Update `updated` to today.

---

## Step 9: Update context/current.json (if exists)

Add REQ file paths to `must_read`. Preserve all other keys.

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
| `prd.md` has no `### REQ-NNN` headings | Report "Nothing to migrate." Stop. |
| `index.yaml` missing | Warn that index will be created fresh; proceed |
| Some REQ files already exist | Skip existing files; note in report |
| User declines migration | Stop; remind user migration is available when ready |

The key principle: **never migrate without user confirmation, preserve originals via backup, never overwrite existing REQ files without explicit approval**.

---

## Later Context Rules

After migration:

1. REQ files in `opendesign/requirements/REQ-NNN-<slug>.md` are the canonical source for each requirement.
2. `prd.md` is the summary view -- product context + REQ overview table.
3. `index.yaml` requirements list stays synchronized with REQ file frontmatter.
4. All commands now read from REQ files.
5. The backup `prd.md.bak` can be deleted once the migration is verified.
