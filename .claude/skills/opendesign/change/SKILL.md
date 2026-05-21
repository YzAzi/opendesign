---
name: change
description: "Project-local fallback for OpenDesign change processing. Creates change records in opendesign/changes/, updates affected REQ files in opendesign/requirements/, updates modules/*.md, and syncs index.yaml. After user confirms, auto-runs impact analysis (use --skip-impact to skip). Use when the plugin skill is unavailable."
---

# OpenDesign Change Fallback

Process a requirement change by recording it, updating all affected documents, and syncing the index. This is a write operation -- it modifies files only after user confirmation. After the change is written, impact analysis runs automatically and appends to the change record. This project-local fallback mirrors the plugin's `opendesign-change` workflow.

Input:

```text
User's change description (natural language)
Optional: --skip-impact flag
Plus existing documents:
  opendesign/requirements/REQ-NNN-<slug>.md
  opendesign/prd.md
  opendesign/index.yaml
  opendesign/modules/*.md
```

Output:

```text
opendesign/changes/<YYYY-MM-DD>-<slug>.md  (created, with ## Impact Analysis appended)
opendesign/requirements/REQ-NNN-<slug>.md   (created or updated -- canonical REQ source)
opendesign/prd.md                           (updated -- REQ overview table)
opendesign/modules/<module-name>.md         (updated -- affected modules)
opendesign/index.yaml                       (updated -- REQ statuses, modules)
```

Rules:
- Always read existing state before writing -- do not lose user edits.
- Present the change plan for user confirmation before writing any file.
- Create the `opendesign/changes/` directory if it does not exist.
- Change records follow a stable format for traceability and review.
- **Update REQ files in `opendesign/requirements/` (not prd.md chapters).** REQ files are canonical.
- Update `prd.md` overview table if REQs are added/removed.
- Update `index.yaml` to reflect new REQ statuses and module changes.
- Follow Chinese-first language convention if existing documents are in Chinese.
- Do not silently fail -- always produce a report with reasoning.
- **After user confirms the change and files are written, auto-run impact analysis.** Append the result to the change record as `## Impact Analysis`.
- **Support `--skip-impact` flag** to skip auto-impact.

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
- `requirements` list (id, title, module, status, priority)
- `modules` list (name, description, owners, paths, requirements, depends_on)
- `updated` field

### 2.2 Read Existing REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ file that may be affected by the change:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract from YAML frontmatter and Markdown body:
- REQ ID, title, status, priority, module
- depends_on, related_files
- Description text
- Acceptance criteria

### 2.3 Read Existing PRD

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

If `PRD_EXISTS`:
- Read the full content.
- Note the language (Chinese or English).
- Note the REQ Overview table.
- Note product-level sections.

If `PRD_MISSING`:
- Warn that no PRD exists, so REQ overview table cannot be updated.
- Proceed with change record creation and REQ file updates.

### 2.4 Read Module Files

```bash
ls opendesign/modules/ 2>/dev/null
```

For each module file that may be affected by the change (identify from the user's description and index.yaml):

```bash
cat opendesign/modules/<module-name>.md
```

Extract:
- Module name, description
- Requirements list
- Dependencies
- Files

### 2.5 Check Changes Directory

```bash
test -d opendesign/changes && echo "CHANGES_DIR_EXISTS" || echo "CHANGES_DIR_MISSING"
```

```bash
ls opendesign/changes/ 2>/dev/null
```

Note existing change records for context. If `CHANGES_DIR_MISSING`, the directory will be created in Step 6.

---

## Step 3: Understand the Change

The user describes their change in natural language. Restate your understanding for confirmation:

```
我理解你提出的变更为：

  <restated change in structured form>

请确认以下内容：
- 变更类型：新增需求 / 修改需求 / 废弃需求 / 其他
- 涉及的 REQ ID：REQ-XXX, REQ-XXX（如果是新需求，我将分配新 ID）
- 涉及模块：<module-name>, <module-name>
- 变更原因：<brief reason>
```

Also note:

```
变更确认后，将自动运行 /opendesign:impact 分析影响范围，
结果写入变更记录的 ## Impact Analysis 章节。

（使用 --skip-impact 跳过自动分析）
```

Wait for user confirmation before proceeding.

---

## Step 4: Identify Affected Elements

Based on the user's confirmed change and the existing state, map the change to concrete elements:

### 4.1 Affected REQs

```
受影响的需求：
  - REQ-XXX: <title> -- <操作：新增/修改/废弃>
    - 当前状态：<status> -> 新状态：<new-status>
    - 变更说明：<what changes in the REQ text>
  - REQ-YYY: <title> -- <操作：新增/修改/废弃>
    ...
```

If the change introduces a new REQ, assign the next available `REQ-NNN` ID (three-digit zero-padded). Derive a slug from the title. If the change deprecates a REQ, set its new status to `Deprecated`.

### 4.2 Affected Modules

```
受影响的模块：
  - <module-name> -- <why it is affected, what section changes>
  - <module-name> -- <why it is affected, what section changes>
```

### 4.3 New or Modified Dependencies

If the change introduces or removes module dependencies:

```
依赖关系变更：
  - <module-A> 新增依赖：<module-B>（原因：<reason>）
  - <module-C> 移除依赖：<module-D>（原因：<reason>）
```

---

## Step 5: Present Change Plan for Confirmation

Before writing any file, present the complete change plan:

```
变更计划预览
=============

变更原因：<reason for the change>

新建/修改需求：
  - REQ-XXX: <title> （新增/修改/废弃）
    - REQ 文件：opendesign/requirements/REQ-XXX-<slug>.md
    - 状态：<new-status>
    - 模块：<module>
    - 优先级：<priority>
    - 验收标准变更：<summary of AC changes>

  - REQ-YYY: <title> （新增/修改/废弃）
    ...

变更记录文件：
  opendesign/changes/<YYYY-MM-DD>-<slug>.md

将修改的文件：
  opendesign/requirements/REQ-XXX-<slug>.md
  opendesign/prd.md（REQ 概览表）
  opendesign/modules/<module-name>.md
  opendesign/index.yaml

确认后将：
1. 创建变更记录到 opendesign/changes/
2. 更新受影响的 REQ 文件（opendesign/requirements/）
3. 更新 prd.md 中的 REQ 概览表
4. 更新受影响的模块文件
5. 更新 index.yaml 中相关 REQ 状态和模块信息
6. 自动运行影响分析（/opendesign:impact），结果写入变更记录
```

Wait for user confirmation before writing.

---

## Step 6: Create Change Record

### 6.1 Ensure Changes Directory Exists

```bash
mkdir -p opendesign/changes
```

### 6.2 Determine Change Slug

Derive a kebab-case slug from the change description. If the user provides one, use it. The slug should be short (3-6 words max) and descriptive.

### 6.3 Determine Date

Use today's date in `YYYY-MM-DD` format.

### 6.4 Write Change Record

Create `opendesign/changes/<YYYY-MM-DD>-<slug>.md`:

```markdown
# Change: <brief title>

**Date**: <YYYY-MM-DD>
**Status**: Confirmed
**Author**: <user or "unknown">

## Change Description

<natural language description of the change in 2-5 sentences>

## Reason

<why this change is being made>

## Affected Requirements

| REQ ID | Title | Operation | Status Change |
|--------|-------|-----------|---------------|
| REQ-XXX | <title> | Added | N/A -> Draft |
| REQ-YYY | <title> | Modified | Confirmed -> Draft |
| REQ-ZZZ | <title> | Deprecated | Confirmed -> Deprecated |

## Affected Modules

| Module | Impact | Details |
|--------|--------|---------|
| <module-name> | <High/Medium/Low> | <specific section or content change> |

## Decision Rationale

<why this specific approach was chosen over alternatives>

## Impact Analysis

<!-- Impact analysis result will be appended here after auto-run -->
```

Note the `## Impact Analysis` placeholder section. This will be filled after the change is confirmed and impact auto-runs.

---

## Step 7: Update Affected REQ Files

For each affected REQ, update the REQ file in `opendesign/requirements/`:

### 7.1 New REQ

If the change creates a new REQ, create `opendesign/requirements/REQ-NNN-<slug>.md`:

```markdown
---
id: REQ-NNN
title: "<title>"
status: Draft
priority: <P0|P1|P2|P3>
module: <module-name>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
depends_on: []
related_files: []
owner_override: null
---

# REQ-NNN: <title>

<description paragraph>

## Acceptance Criteria

- <criterion 1>
- <criterion 2>
```

### 7.2 Modified REQ

If the change modifies an existing REQ, update the existing `opendesign/requirements/REQ-NNN-<slug>.md`:
- Update YAML frontmatter: `status`, `updated`, `priority`, `module` as needed.
- Update Markdown body: description paragraphs, acceptance criteria.
- Preserve all content that is not explicitly changed.
- Update `**updated**` to today's date. Keep `**created**` as the original date.

### 7.3 Deprecated REQ

If the change deprecates a REQ, update its frontmatter `status` to `Deprecated` in the REQ file. Add a note at the end of the body:

```markdown
**Deprecated**: <date> -- <reason>. Superseded by: REQ-XXX.
```

Do NOT delete the REQ file. Deprecated REQs are preserved for traceability.

---

## Step 8: Update prd.md (REQ Overview Table)

Update the `## REQ Overview` table in `prd.md` to reflect any new, modified, or deprecated REQs:

- Add rows for new REQs.
- Update status/priority for modified REQs.
- Mark deprecated REQs in the table.

Do NOT embed full REQ text in prd.md. The REQ overview table references `opendesign/requirements/REQ-NNN-<slug>.md`.

---

## Step 9: Update Affected Module Files

For each affected module, update `opendesign/modules/<module-name>.md`:

### 9.1 Requirements Section

- If the change adds a REQ to this module, add it to the `## Requirements` list with a link to the REQ file.
- If the change removes a REQ from this module, mark it as deprecated or remove it.
- If the change modifies a REQ that belongs to this module, update the one-line summary if the title changed.

### 9.2 Dependencies Section

If module dependencies changed, update the `## Dependencies` list.

### 9.3 Files Section

If key files changed (new code paths, removed files), update the `## Files` list.

---

## Step 10: Update index.yaml

### 10.1 Update requirements Section

For each affected REQ:

```yaml
requirements:
  - id: REQ-XXX
    title: "<new or updated title>"
    module: <module-name>
    status: <new-status>
    priority: <priority>
```

- If a new REQ was created, add it to the `requirements` list.
- If a REQ was modified, update its `title`, `status`, or `module` fields.
- If a REQ was deprecated, set `status: Deprecated` instead of removing it.
- If a REQ changed module, update the `module` field and adjust both old and new module entries accordingly.

### 10.2 Update modules Section

For each affected module:

- Update `requirements` list to reflect the current set of assigned REQs.
- Update `depends_on` if dependencies changed.

### 10.3 Update the updated Field

Set `updated` to today's date.

### 10.4 Write

Write the updated `opendesign/index.yaml`.

---

## Step 11: Update context/current.json (if exists)

If `opendesign/context/current.json` exists:

```bash
cat opendesign/context/current.json 2>/dev/null
```

Update:
- Set `active_change` to `opendesign/changes/<YYYY-MM-DD>-<slug>.md`.
- Set `affected_requirements` to the list of affected REQ IDs.
- Set `affected_modules` to the list of affected module names.
- Adjust `must_read` to include the new change record, affected REQ files, and any affected module files.

Preserve all other keys.

---

## Step 12: Auto-Run Impact Analysis

**Unless `--skip-impact` was specified**, run impact analysis now.

Check for `--skip-impact`:

If the user passed `--skip-impact`:
- Skip this step.
- Note in the report: "Impact analysis skipped (--skip-impact)."

If `--skip-impact` was NOT passed:
1. Load the impact workflow from `.claude/skills/opendesign/impact/SKILL.md`.
2. Use the newly created change record as the analysis target.
3. Run the full impact analysis (Steps 1-9 from the impact workflow).
4. Take the resulting impact report and append it to the change record under the `## Impact Analysis` section.
5. The appended content should be the structured impact report, formatted as:

```markdown
## Impact Analysis

*Auto-generated on <YYYY-MM-DD>*

### Change Overview

<2-3 sentence summary>

### Direct Impacts

#### Affected REQs
| REQ ID | Title | Module | Status | Priority | Impact |
|--------|------|--------|--------|----------|--------|
| ... | ... | ... | ... | ... | ... |

#### Affected Modules
| Module | Dependents | Paths | Impact |
|--------|-----------|-------|--------|
| ... | ... | ... | ... |

### Cascading Impacts (L1-L5)

<impact radius analysis from impact workflow>

### Risk Assessment

| Level | Impact Path | Factors | Mitigation |
|-------|-------------|---------|------------|
| ... | ... | ... | ... |

### Suggested Tasks

| Task | Type | Related REQ | Priority |
|------|------|-------------|----------|
| ... | ... | ... | ... |
```

---

## Step 13: Report Result

```
OpenDesign change complete.

变更记录已创建：opendesign/changes/<YYYY-MM-DD>-<slug>.md

受影响的文件：
  Written:
    opendesign/changes/<YYYY-MM-DD>-<slug>.md
    opendesign/requirements/REQ-XXX-<slug>.md (NEW)

  Updated:
    opendesign/requirements/REQ-YYY-<slug>.md (REQ text updated)
    opendesign/prd.md (REQ overview table)
    opendesign/modules/<module-name>.md
    opendesign/index.yaml (requirements and modules)

  Context updated:
    opendesign/context/current.json (active_change, affected_requirements)

变更摘要：
  - 新增需求：<N>（REQ-XXX, ...）
  - 修改需求：<N>（REQ-YYY, ...）
  - 废弃需求：<N>（REQ-ZZZ, ...）
  - 受影响模块：<N>（<module-name>, ...）

Impact analysis: <Completed and appended to change record | Skipped (--skip-impact)>
```

English next steps:

```
Next steps:
  1. Review the impact analysis appended to the change record
  2. Run /opendesign:review to verify consistency after the change
  3. Review the updated REQ text in opendesign/requirements/
  4. If a Trellis task is active, update its context with the new change record
  5. Re-run /opendesign:impact independently if more depth is needed
```

Chinese next steps:

```
下一步建议：
  1. 检查变更记录中的影响分析结果
  2. 运行 /opendesign:review 验证变更后文档一致性
  3. 检查 opendesign/requirements/ 中的 REQ 文件
  4. 如果有活跃的 Trellis task，更新其 context 引入新变更记录
  5. 如需更深入分析，可单独运行 /opendesign:impact
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  6. (Optional) Trellis detected. Create a task if this change requires development work:
     python3 ./.trellis/scripts/task.py create "Implement <change-summary>"
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| `prd.md` missing | Warn that REQ overview table cannot be updated; create change record and REQ files only; advise user to run `/opendesign:prd` first |
| No `modules/` directory | Note limitation; update REQ files and `index.yaml` only; suggest running `/opendesign:discover` |
| No `requirements/` directory | Create it (if creating new REQ files); or warn if modifying existing REQs without any REQ files |
| No `changes/` directory | Create it (Step 6.1) |
| User's change description is vague | Ask clarifying questions before proceeding (Step 3) |
| Change does not map to any existing REQ | Treat as entirely new; assign the next REQ ID; create new REQ file |
| Change would deprecate the last REQ in a module | Warn the user; confirm the module should remain or be removed |
| REQ ID format is non-standard | Normalize to `REQ-NNN` (three-digit zero-padded) |
| `--skip-impact` passed | Skip Step 12; note in report |
| Impact analysis fails or encounters errors | Still report the change as complete; note that impact analysis had issues and suggest running `/opendesign:impact` manually |

The key principle: **always read before writing, present the plan for confirmation, never silently overwrite, preserve all content not explicitly changed. REQ files are canonical. Auto-run impact after confirm.**

---

## Later Context Rules

After a change is recorded:

1. The change record in `opendesign/changes/` is the authoritative audit trail.
2. REQ files in `opendesign/requirements/` are the canonical current-state documents.
3. `prd.md` is the summary view -- REQ overview table, not full REQ text.
4. `index.yaml` is the machine-readable index; it must stay in sync with REQ files.
5. Impact analysis is appended to the change record automatically (unless `--skip-impact`).
6. Run `/opendesign:review` after a change to catch consistency issues.
7. Run `/opendesign:impact` independently for deeper analysis.
8. Refer to the change record filename in Trellis task prd.md for traceability.
