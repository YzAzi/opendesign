---
name: opendesign-prd
description: "Generate or update a comprehensive PRD document. Reads existing opendesign/prd.md, modules/*.md, and index.yaml, then produces a structured PRD with Goal, Requirements (REQ-NNN), Modules overview, and Acceptance Criteria. Use when the user runs /opendesign:prd or asks to generate/update the PRD."
---

# OpenDesign PRD

Generate or update `opendesign/prd.md` as a comprehensive product requirements document. This command integrates module information from `/opendesign:discover` outputs and existing REQ definitions to produce a complete, structured PRD.

Output:

```text
opendesign/prd.md          (written or updated)
opendesign/context/current.json  (updated if exists — affected_requirements)
```

Rules:
- Always read existing state before writing — do not lose user edits.
- Integrate module information from `index.yaml` and `modules/*.md`.
- Follow Chinese-first language convention if existing `prd.md` is in Chinese, else English.
- Do not overwrite existing REQ IDs unless the user confirms the change.
- New REQ IDs must follow `REQ-NNN` (three-digit zero-padded) format.
- Output the draft for user review before finalizing — let the user confirm or request changes.
- Do not silently fail — always produce a report with reasoning.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first. Stop here.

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

### 2.2 Read Existing PRD

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_NEW"
```

If `PRD_EXISTS`:
- Read the full content.
- Note the language (Chinese or English).
- Note existing REQ IDs (`### REQ-NNN` headings).
- Note existing sections (Goal, Requirements, Modules, Acceptance Criteria, etc.).

If `PRD_NEW`:
- This is a fresh PRD generation.
- Detect language from index.yaml context or ask the user.

### 2.3 Read Module Files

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

### 2.4 Read Context Manifest

```bash
cat opendesign/context/current.json 2>/dev/null && echo "CONTEXT_EXISTS" || echo "CONTEXT_NEW"
```

If `CONTEXT_EXISTS`, note the current `affected_requirements` and `must_read` — these may need updating after PRD generation.

---

## Step 3: Detect Language

If `prd.md` already exists, determine the primary language:

- If the existing `prd.md` is predominantly Chinese (Chinese characters > 50%), continue in Chinese.
- Otherwise, use English.

If `prd.md` does not exist, ask the user for their preferred language (Chinese or English).

---

## Step 4: Assemble PRD Structure

Build the PRD with the following sections. Adjust section naming to match the detected language.

### 4.1 Goal / 产品目标

Write a 2-4 sentence summary of the product goal. Derive from:
- `index.yaml` product context (if any)
- Module descriptions from `modules/*.md`
- Existing `prd.md` goal section (if present)

### 4.2 Requirements / 功能需求

List each requirement as a `### REQ-NNN` heading with:

```markdown
### REQ-NNN: <title>

**Status**: <Draft|Confirmed|In-Progress|Done>
**Priority**: <P0|P1|P2|P3>
**Module**: <module-name>

<description paragraph>

**Acceptance Criteria**:
- <criterion 1>
- <criterion 2>
```

Source REQ data from:
1. Existing `prd.md` REQ headings (preserve all existing REQs).
2. `index.yaml` requirements list.
3. Module files that reference REQ IDs.

Rules:
- If a REQ exists in `index.yaml` but not in `prd.md`, add it.
- If a REQ exists in `prd.md` but not in `index.yaml`, add it to the index update list.
- If a module file references a REQ that does not exist anywhere, note it as a gap.
- Never delete an existing REQ without user confirmation.
- Assign sequential `REQ-NNN` IDs starting from the highest existing number when creating new REQs.

### 4.3 Modules Overview / 模块概览

Generate a summary table or list of all modules, derived from `index.yaml` and `modules/*.md`:

```markdown
## Modules

| Module | Description | Requirements | Dependencies |
|--------|-------------|-------------|--------------|
| auth | User authentication and session management | REQ-001, REQ-004 | shared |
| billing | Payment and subscription handling | REQ-002 | shared |
```

### 4.4 Acceptance Criteria Summary / 验收标准汇总

Collect all acceptance criteria from all REQs into a single checklist section:

```markdown
## Acceptance Criteria Summary

- [ ] REQ-001: <first criterion>
- [ ] REQ-001: <second criterion>
- [ ] REQ-002: <first criterion>
```

### 4.5 Out of Scope / 非目标范围

If existing `prd.md` has an "Out of Scope" section, preserve and update it. Otherwise, generate one based on module boundaries and explicit exclusions found in the documents.

### 4.6 Risks and Open Questions / 风险与待确认

Collect any risks or open questions from module files and existing PRD. If none, add a placeholder inviting the user to fill in.

---

## Step 5: Present Draft to User

Before writing, present the draft PRD structure and key decisions:

```
PRD Draft Preview
=================

Language: <Chinese|English>
Existing REQs preserved: REQ-001, REQ-002, ...
New REQs added: REQ-XXX, REQ-XXX
Gaps found (REQ referenced but not defined): <list or "None">

Section outline:
  - Goal
  - Requirements (N REQs)
  - Modules Overview (N modules)
  - Acceptance Criteria Summary
  - Out of Scope
  - Risks and Open Questions

Confirm to generate `opendesign/prd.md`? I will preserve all existing content and only add/update where needed.
```

Wait for user confirmation before writing.

---

## Step 6: Write prd.md

Write the assembled PRD to `opendesign/prd.md`. Preserve all existing REQ content that was not explicitly changed.

---

## Step 7: Update index.yaml

### 7.1 Sync Requirements to index.yaml

Ensure every REQ in `prd.md` has a corresponding entry in `index.yaml` `requirements`:

```yaml
requirements:
  - id: REQ-001
    title: "<title from prd.md>"
    module: <module-name>
    status: <status>
    priority: <priority>
```

If a REQ is in `prd.md` but missing from `index.yaml`, add it. If a REQ is in `index.yaml` but missing from `prd.md`, mark it as `status: Deprecated` instead of removing it.

### 7.2 Update the updated Field

Set `updated` to today's date.

### 7.3 Write

Write the updated `opendesign/index.yaml`.

---

## Step 8: Update context/current.json (if exists)

If `opendesign/context/current.json` exists, update `affected_requirements` to include all REQ IDs from the PRD:

```bash
cat opendesign/context/current.json 2>/dev/null
```

Update the `affected_requirements` array with the complete list of REQ IDs. Preserve all other keys.

---

## Step 9: Report Result

```
OpenDesign PRD complete.

Language: <Chinese|English>

Written:
  opendesign/prd.md (<N> REQs, <N> modules)

Updated:
  opendesign/index.yaml (requirements section synced)

Context updated:
  opendesign/context/current.json (affected_requirements)

Gaps (REQ referenced in modules but not defined):
  <list or "None">
```

English next steps:

```
Next steps:
  1. Review opendesign/prd.md and verify all REQ acceptance criteria
  2. Run /opendesign:review to validate the PRD for consistency and completeness
  3. Assign REQs to modules by running /opendesign:discover again
```

Chinese next steps:

```
下一步建议：
  1. 检查 opendesign/prd.md 并确认所有 REQ 验收标准
  2. 运行 /opendesign:review 验证 PRD 的一致性和完整性
  3. 重新运行 /opendesign:discover 将 REQ 分配到模块
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  4. (Optional) Trellis detected. Create a task for REQ-driven development:
     python3 ./.trellis/scripts/task.py create "Implement <first-REQ-title>"
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `prd.md` not found (fresh init) | Generate from scratch using modules and index |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| No `modules/` directory | Generate PRD from index.yaml requirements only; note that `/opendesign:discover` should be run |
| REQ ID collision or gap | Report gap, do not silently reassign IDs |
| Existing PRD in unknown format | Preserve existing content, add missing sections, ask user to confirm structural changes |

The key principle: **always read before writing, preserve existing content, let the user confirm structural changes**.

---

## Later Context Rules

After PRD generation completes, when implementing requirements:

1. Read `opendesign/prd.md` for the full requirement text and acceptance criteria.
2. Read `opendesign/index.yaml` for module-to-REQ mapping.
3. Read `opendesign/modules/<module-name>.md` when working on a specific module.
4. Refer to REQ IDs in commit messages and Trellis task descriptions.
5. Use `opendesign/context/current.json` for AI context loading.
