---
name: opendesign-prd
description: "Generate or update REQ files (opendesign/requirements/REQ-NNN-<slug>.md) as canonical requirement source and opendesign/prd.md as summary view. Reads modules, index.yaml, and existing REQ files. Detects old embedded REQs and prompts migration. Use when the user runs /opendesign:prd or asks to generate/update the PRD."
---

# OpenDesign PRD

Generate or update REQ files (`opendesign/requirements/REQ-NNN-<slug>.md`) as the canonical requirement source and `opendesign/prd.md` as the summary view. This command integrates module information from `/opendesign:discover` outputs and existing REQ definitions.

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
- Output the draft for user review before finalizing.
- Do not silently fail -- always produce a report with reasoning.
- **Never dual-write full REQ content** to both `prd.md` and a REQ file.

---

## Step 0: Detect Old-Style PRD (Migration Check)

```bash
grep -c '^### REQ-' opendesign/prd.md 2>/dev/null || echo "0"
```

If count > 0: Warn about old-style prd.md with embedded REQ chapters. Suggest running `/opendesign:migrate`. Offer options: A (stop and migrate first), B (continue with old-style), C (fresh generation with new structure).

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init` first. Stop.

---

## Step 2: Read Existing State

Read `index.yaml`, existing REQ files (`ls opendesign/requirements/`) with their YAML frontmatter and Markdown body, existing `prd.md`, module files, and context manifest.

---

## Step 3: Detect Language

Chinese > 50% characters in existing prd.md → Chinese, otherwise English. Ask if new.

---

## Step 4: Assemble REQ Data

Source REQ data from existing REQ files, index.yaml requirements list, and module files. Never dual-write full REQ text.

---

## Step 5: Generate REQ Files

For each REQ, write `opendesign/requirements/REQ-NNN-<slug>.md` with YAML frontmatter:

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

All frontmatter fields required. Slug from title (kebab-case). Never overwrite without confirmation.

---

## Step 6: Present Draft to User

Show REQ files to create/update and PRD summary structure. Wait for confirmation.

---

## Step 7: Write REQ Files

Write each new or updated REQ file.

---

## Step 8: Write prd.md (Summary View)

Write `prd.md` as summary view: Product Positioning, Target Users, Core Problem, MVP Features, REQ Overview table, Module Overview table, Acceptance Criteria Summary, Non-Functional Requirements, Out of Scope, Risks/Open Questions. Do NOT embed full REQ text.

---

## Step 9: Update index.yaml

Sync requirements from REQ file frontmatter. Update `updated` field.

---

## Step 10: Update context/current.json (if exists)

Update `affected_requirements` and `must_read` to include all REQ files.

---

## Step 11: Report Result

```
OpenDesign PRD complete.

Written:
  opendesign/requirements/REQ-001-<slug>.md
  opendesign/requirements/REQ-002-<slug>.md

Updated:
  opendesign/prd.md (summary view -- <N> REQs, <N> modules)
  opendesign/index.yaml (requirements section synced)
```

Next steps: Review REQ files, review prd.md, run `/opendesign:review`, run `/opendesign:discover`.

### Trellis Detection

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If exists, suggest creating a Trellis task.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| Old-style prd.md detected | Prompt user to migrate first |
| `prd.md` not found | Generate REQ files from index.yaml; create new prd.md as summary view |
| `index.yaml` missing | Stop, suggest `/opendesign:init` |
| No `modules/` directory | Generate from index.yaml only |
| REQ ID collision or gap | Report, don't reassign silently |

---

## Later Context Rules

1. Read `prd.md` for product context and REQ overview.
2. Read specific REQ files for full requirement text and acceptance criteria.
3. Read `index.yaml` for module-to-REQ mapping.
4. Read `modules/<module-name>.md` for module details.
5. Refer to REQ IDs in commit messages and Trellis task descriptions.
