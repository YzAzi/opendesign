---
name: prd
description: "Project-local fallback for OpenDesign PRD generation. Generates or updates opendesign/requirements/REQ-NNN-<slug>.md files (canonical source) and opendesign/prd.md (summary view). Reads modules, index.yaml, and existing REQ files. Use when the plugin skill is unavailable."
---

# OpenDesign PRD Fallback

Generate or update REQ files (`opendesign/requirements/REQ-NNN-<slug>.md`) as the canonical requirement source and `opendesign/prd.md` as the summary view. This project-local fallback mirrors the plugin's `opendesign-prd` workflow.

Output:

```text
opendesign/requirements/REQ-NNN-<slug>.md  (created or updated -- canonical REQ source)
opendesign/prd.md                           (updated -- summary view with overview table)
opendesign/context/current.json             (updated if exists -- affected_requirements)
```

Rules:
- Always read existing state before writing -- do not lose user edits.
- REQ files in `opendesign/requirements/` are the canonical source for each requirement.
- `prd.md` is a summary view: product context + REQ overview table + module overview. Do NOT embed full REQ text.
- Integrate module information from `index.yaml` and `modules/*.md`.
- Follow Chinese-first language convention if existing documents are in Chinese, else English.
- Do not overwrite existing REQ IDs unless the user confirms the change.
- New REQ IDs must follow `REQ-NNN` (three-digit zero-padded) format.
- Derive file slug from REQ title using kebab-case.
- Output the draft for user review before finalizing -- let the user confirm or request changes.
- Do not silently fail -- always produce a report with reasoning.
- **Never dual-write full REQ content** to both `prd.md` and a REQ file. The REQ file is the single source of truth.

---

## Step 0: Detect Old-Style PRD (Migration Check)

Before generating, check whether the existing `prd.md` uses the old embedded-REQ format:

```bash
grep -c '^### REQ-' opendesign/prd.md 2>/dev/null || echo "0"
```

If the count is > 0:

```
⚠ Detected old-style prd.md with <N> embedded REQ chapters.

OpenDesign v0.3 uses independent REQ files (opendesign/requirements/REQ-NNN-<slug>.md)
as the canonical requirement source. The prd.md becomes a summary view.

To migrate:
  Run /opendesign:migrate to extract REQs into individual files.
  Or load the fallback at .claude/skills/opendesign/migrate/SKILL.md.

I can:
  A. Stop and run migration first (/opendesign:migrate)
  B. Continue with old-style PRD update (embedded chapters) for now
  C. Do a fresh generation with new REQ file structure

Which would you prefer?
```

Wait for user's choice before proceeding.

**If the user chooses A**: Stop. Tell them to run `/opendesign:migrate` or load the fallback at `.claude/skills/opendesign/migrate/SKILL.md`.

**If the user chooses B**: Continue with the old workflow (embedded REQ chapters in prd.md). This is the v0.2 compatibility path.

**If the user chooses C**: Proceed with the new REQ file structure below.

**If count == 0**: Proceed directly to Step 1 (already using new structure, or fresh project).

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Read Existing State

### 2.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract:
- Existing `requirements` list (id, title, module, status, priority)
- Existing `modules` list (name, description, owners, paths, requirements, depends_on)
- Any `product_name` or `updated` fields

### 2.2 Read Existing REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ file found, read it:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract from YAML frontmatter and Markdown body:
- REQ ID, title, status, priority, module
- depends_on, related_files
- Description text
- Acceptance criteria

### 2.3 Read Existing PRD (Summary View)

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_NEW"
```

If `PRD_EXISTS`:
- Read the full content.
- Note the language (Chinese or English).
- Note the REQ Overview table.
- Note product-level sections (Positioning, Target Users, Core Problem, MVP Features, etc.).

If `PRD_NEW`:
- This is a fresh PRD generation.
- Detect language from index.yaml context or ask the user.

### 2.4 Read Module Files

```bash
ls opendesign/modules/ 2>/dev/null
```

For each module file found, read it:

```bash
cat opendesign/modules/<module-name>.md
```

Extract:
- Module name, description
- Assigned REQ IDs
- Dependencies
- Key files

### 2.5 Read Context Manifest

```bash
cat opendesign/context/current.json 2>/dev/null && echo "CONTEXT_EXISTS" || echo "CONTEXT_NEW"
```

If `CONTEXT_EXISTS`, note the current `affected_requirements` and `must_read` -- these may need updating after PRD generation.

---

## Step 3: Detect Language

If `prd.md` already exists, determine the primary language:

- If the existing `prd.md` is predominantly Chinese (Chinese characters > 50%), continue in Chinese.
- Otherwise, use English.

If `prd.md` does not exist, ask the user for their preferred language (Chinese or English).

---

## Step 4: Assemble REQ Data

Source REQ data from:
1. Existing REQ files in `opendesign/requirements/` (preserve all existing REQs).
2. `index.yaml` requirements list.
3. Module files that reference REQ IDs.

Rules:
- If a REQ exists in `index.yaml` but no REQ file, create the missing REQ file.
- If a REQ file exists but not in `index.yaml`, add it to the index update list.
- If a module file references a REQ that does not exist anywhere, note it as a gap.
- Never delete an existing REQ without user confirmation.
- Assign sequential `REQ-NNN` IDs starting from the highest existing number when creating new REQs.
- Derive file slug from REQ title using kebab-case.
- **Never dual-write full REQ text** -- the REQ file is the single source of truth.

---

## Step 5: Generate REQ Files

For each REQ (existing or new), write `opendesign/requirements/REQ-NNN-<slug>.md`:

```markdown
---
id: REQ-NNN
title: "<requirement title>"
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
- All frontmatter fields must be present.
- `owner_override` is always `null` (reserved for future use).
- `depends_on` lists REQ IDs this REQ depends on.
- `related_files` lists key file paths or glob patterns related to this REQ.
- `created` uses the existing REQ file's created date, or today if new.
- `updated` is always today's date.
- The slug is derived from the title using kebab-case (lowercase, hyphens for spaces/punctuation).
- Check before creating:

```bash
ls opendesign/requirements/REQ-NNN-*.md 2>/dev/null
```

If a file already exists for a given REQ-NNN:
- Do NOT overwrite unless user confirmed in Step 6.
- If updating, preserve the `created` date and only update fields the user changed.

---

## Step 6: Present Draft to User

Before writing, present the draft structure and key decisions:

```
PRD Draft Preview
=================

Language: <Chinese|English>

REQ files to create/update:
  ✓ opendesign/requirements/REQ-001-user-login.md (existing -- preserved)
  + opendesign/requirements/REQ-002-billing-setup.md (NEW)
  ~ opendesign/requirements/REQ-003-module-discovery.md (updated)

Existing REQs preserved: REQ-001, REQ-003
New REQs added: REQ-002
Gaps found (REQ referenced but not defined): <list or "None">

PRD summary view will include:
  - Product Positioning
  - Target Users
  - Core Problem
  - MVP Features
  - REQ Overview table (N REQs)
  - Module Overview table (N modules)
  - Non-Functional Requirements
  - Out of Scope
  - Open Questions

Confirm to generate? I will preserve all existing content and only add/update where needed.
```

Wait for user confirmation before writing.

---

## Step 7: Write REQ Files

Write each new or updated REQ file to `opendesign/requirements/REQ-NNN-<slug>.md`.

---

## Step 8: Write prd.md (Summary View)

Write `opendesign/prd.md` as a summary view:

```markdown
# <Project Name> Product Requirements Document
Status: Draft
Updated: <YYYY-MM-DD>

## 1. Product Positioning
<2-4 sentence summary of the product goal>

## 2. Target Users
<Primary and secondary users>

## 3. Core Problem
<User pain points>

## 4. MVP Features
<Scope overview>

## 5. REQ Overview

| REQ ID | Title | Status | Priority | Module |
|--------|-------|--------|----------|--------|
| REQ-001 | <title> | <status> | <priority> | <module> |
| REQ-002 | <title> | <status> | <priority> | <module> |

Full requirement details are in `opendesign/requirements/REQ-NNN-<slug>.md`.

## 6. Module Overview

| Module | Description | Requirements | Dependencies |
|--------|-------------|-------------|--------------|
| <module> | <description> | REQ-NNN | <depends_on> |

## 7. Acceptance Criteria Summary

- [ ] REQ-001: <first criterion>
- [ ] REQ-001: <second criterion>
- [ ] REQ-002: <first criterion>

## 8. Non-Functional Requirements
<Performance, security, maintainability>

## 9. Out of Scope
<Non-goals>

## 10. Risks and Open Questions
<Unresolved items>
```

Rules:
- The `## 5. REQ Overview` table summarizes all REQs. Do NOT embed full REQ text.
- The `## 6. Module Overview` table summarizes all modules from `index.yaml` and `modules/*.md`.
- The `## 7. Acceptance Criteria Summary` collects ACs from all REQ files into a checklist.
- Preserve product-level sections from existing `prd.md`.
- The canonical requirement source is `opendesign/requirements/REQ-NNN-<slug>.md`.

---

## Step 9: Update index.yaml

### 9.1 Sync Requirements to index.yaml

Ensure every REQ file has a corresponding entry in `index.yaml` `requirements`:

```yaml
requirements:
  - id: REQ-001
    title: "<title from REQ file frontmatter>"
    module: <module-name>
    status: <status>
    priority: <priority>
```

If a REQ file exists but its REQ ID is not in `index.yaml`, add it. If a REQ is in `index.yaml` but no REQ file exists, mark it as `status: Deprecated` instead of removing it.

### 9.2 Update the updated Field

Set `updated` to today's date.

### 9.3 Write

Write the updated `opendesign/index.yaml`.

---

## Step 10: Update context/current.json (if exists)

If `opendesign/context/current.json` exists:

```bash
cat opendesign/context/current.json 2>/dev/null
```

Update:
- `affected_requirements` to include all REQ IDs.
- `must_read` to include all REQ files: `"opendesign/requirements/REQ-NNN-<slug>.md"`.
- Keep `"opendesign/prd.md"` and `"opendesign/index.yaml"` in `must_read`.

Preserve all other keys.

---

## Step 11: Report Result

```
OpenDesign PRD complete.

Language: <Chinese|English>

Written:
  opendesign/requirements/REQ-001-<slug>.md
  opendesign/requirements/REQ-002-<slug>.md

Updated:
  opendesign/prd.md (summary view -- <N> REQs, <N> modules)
  opendesign/index.yaml (requirements section synced)

Context updated:
  opendesign/context/current.json (affected_requirements, must_read)

Gaps (REQ referenced in modules but not defined):
  <list or "None">
```

English next steps:

```
Next steps:
  1. Review each opendesign/requirements/REQ-NNN-<slug>.md for accuracy
  2. Review opendesign/prd.md for completeness of the overview tables
  3. Run /opendesign:review to validate the PRD for consistency and completeness
  4. Assign REQs to modules by running /opendesign:discover again
```

Chinese next steps:

```
下一步建议：
  1. 检查每个 opendesign/requirements/REQ-NNN-<slug>.md 文件
  2. 检查 opendesign/prd.md 概览表是否完整
  3. 运行 /opendesign:review 验证 PRD 的一致性和完整性
  4. 重新运行 /opendesign:discover 将 REQ 分配到模块
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  5. (Optional) Trellis detected. Create a task for REQ-driven development:
     python3 ./.trellis/scripts/task.py create "Implement <first-REQ-title>"
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| Old-style prd.md detected (embedded REQs) | Prompt user to migrate first (Step 0) |
| `prd.md` not found (fresh init) | Generate REQ files from index.yaml requirements; create new prd.md as summary view |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| No `modules/` directory | Generate REQ files and prd.md from index.yaml only; note that `/opendesign:discover` should be run |
| No `requirements/` directory | Create it; generate REQ files fresh from index.yaml |
| REQ ID collision or gap | Report gap, do not silently reassign IDs |
| Existing REQ file in unknown format | Preserve existing content, add missing sections, ask user to confirm changes |

The key principle: **REQ files are canonical. prd.md is summary view. Always read before writing, preserve existing content, let the user confirm structural changes. Never dual-write full REQ content.**

---

## Later Context Rules

After PRD generation completes, when implementing requirements:

1. Read `opendesign/prd.md` for product context and REQ overview.
2. Read the specific `opendesign/requirements/REQ-NNN-<slug>.md` for full requirement text and acceptance criteria.
3. Read `opendesign/index.yaml` for module-to-REQ mapping.
4. Read `opendesign/modules/<module-name>.md` when working on a specific module.
5. Refer to REQ IDs in commit messages and Trellis task descriptions.
6. Use `opendesign/context/current.json` for AI context loading.
