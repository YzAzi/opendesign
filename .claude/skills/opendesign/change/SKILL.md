---
name: change
description: "Project-local fallback for OpenDesign change processing. Creates change records in opendesign/changes/, updates affected REQs in prd.md and modules/*.md, and syncs index.yaml. Use when the plugin skill is unavailable."
---

# OpenDesign Change Fallback

Process a requirement change by recording it, updating all affected documents, and syncing the index. This is a write operation -- it modifies files only after user confirmation. This project-local fallback mirrors the plugin's `opendesign-change` workflow.

Input:

```text
User's change description (natural language)
Plus existing documents:
  opendesign/prd.md
  opendesign/index.yaml
  opendesign/modules/*.md
```

Output:

```text
opendesign/changes/<YYYY-MM-DD>-<slug>.md  (created)
opendesign/prd.md                           (updated -- affected REQ sections)
opendesign/modules/<module-name>.md         (updated -- affected modules)
opendesign/index.yaml                       (updated -- REQ statuses, modules)
```

Rules:
- Always read existing state before writing -- do not lose user edits.
- Present the change plan for user confirmation before writing any file.
- Create the `opendesign/changes/` directory if it does not exist.
- Change records follow a stable format for traceability and review.
- Update REQ text in `prd.md` and module files only after user confirms.
- Update `index.yaml` to reflect new REQ statuses and module changes.
- Follow Chinese-first language convention if existing documents are in Chinese.
- Do not silently fail -- always produce a report with reasoning.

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

### 2.2 Read Existing PRD

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

If `PRD_EXISTS`:
- Read the full content.
- Note the language (Chinese or English).
- Note all `### REQ-NNN` headings with their status, priority, module, description, and acceptance criteria.
- Note the PRD's overall structure (Goal, Requirements, Modules, Out of Scope, etc.).

If `PRD_MISSING`:
- Warn that no PRD exists, so REQ sections cannot be updated.
- Proceed with change record creation only; note that `prd.md` must be created separately.

### 2.3 Read Module Files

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

### 2.4 Check Changes Directory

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

If the change introduces a new REQ, assign the next available `REQ-NNN` ID (three-digit zero-padded). If the change deprecates a REQ, set its new status to `Deprecated`.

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
    - 状态：<new-status>
    - 模块：<module>
    - 优先级：<priority>
    - 验收标准变更：<summary of AC changes>

  - REQ-YYY: <title> （新增/修改/废弃）
    ...

变更记录文件：
  opendesign/changes/<YYYY-MM-DD>-<slug>.md

将修改的文件：
  opendesign/prd.md
  opendesign/modules/<module-name>.md
  opendesign/index.yaml

确认后将：
1. 创建变更记录到 opendesign/changes/
2. 更新 prd.md 中受影响的 REQ 段落
3. 更新受影响的模块文件
4. 更新 index.yaml 中相关 REQ 状态和模块信息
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

## Next Steps

1. 运行 `/opendesign:impact` 分析此变更的影响范围
2. 运行 `/opendesign:review` 审查更新后的需求文档一致性
3. 确认 PRD 和模块文件中的 REQ 文本是否需要进一步调整
```

---

## Step 7: Update Affected REQs in prd.md

For each affected REQ in `prd.md`:

### 7.1 New REQ

If the change creates a new REQ, add a new `### REQ-NNN` section in the Requirements/功能需求 section of `prd.md`. Place it in a logical position (near related REQs, or at the end of the section).

```markdown
### REQ-NNN: <title>

**Status**: Draft
**Priority**: <P0|P1|P2|P3>
**Module**: <module-name>

<description paragraph>

**Acceptance Criteria**:
- <criterion 1>
- <criterion 2>
```

### 7.2 Modified REQ

If the change modifies an existing REQ, update the relevant paragraph or acceptance criteria within the existing `### REQ-NNN` section. Preserve all content that is not explicitly changed. Update the `**Status**` field if needed (e.g., from `Confirmed` back to `Draft` to signal re-review needed).

### 7.3 Deprecated REQ

If the change deprecates a REQ, update its `**Status**` to `Deprecated`. Add a note at the end of the REQ section:

```markdown
**Deprecated**: <date> -- <reason>. Superseded by: REQ-XXX.
```

Do NOT delete the REQ section from `prd.md`. Deprecated REQs are preserved for traceability.

---

## Step 8: Update Affected Module Files

For each affected module, update `opendesign/modules/<module-name>.md`:

### 8.1 Requirements Section

- If the change adds a REQ to this module, add it to the `## Requirements` list.
- If the change removes a REQ from this module, mark it as deprecated or remove it.
- If the change modifies a REQ that belongs to this module, update the one-line summary if the title changed.

### 8.2 Dependencies Section

If module dependencies changed, update the `## Dependencies` list.

### 8.3 Files Section

If key files changed (new code paths, removed files), update the `## Files` list.

---

## Step 9: Update index.yaml

### 9.1 Update requirements Section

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

### 9.2 Update modules Section

For each affected module:

- Update `requirements` list to reflect the current set of assigned REQs.
- Update `depends_on` if dependencies changed.

### 9.3 Update the updated Field

Set `updated` to today's date.

### 9.4 Write

Write the updated `opendesign/index.yaml`.

---

## Step 10: Update context/current.json (if exists)

If `opendesign/context/current.json` exists:

```bash
cat opendesign/context/current.json 2>/dev/null
```

Update:
- Set `active_change` to `opendesign/changes/<YYYY-MM-DD>-<slug>.md`.
- Set `affected_requirements` to the list of affected REQ IDs.
- Set `affected_modules` to the list of affected module names.
- Adjust `must_read` to include the new change record and any affected module files.

Preserve all other keys.

---

## Step 11: Report Result

```
OpenDesign change complete.

变更记录已创建：opendesign/changes/<YYYY-MM-DD>-<slug>.md

受影响的文件：
  Written:
    opendesign/changes/<YYYY-MM-DD>-<slug>.md

  Updated:
    opendesign/prd.md (REQ sections: REQ-XXX, REQ-YYY)
    opendesign/modules/<module-name>.md
    opendesign/index.yaml (requirements and modules)

  Context updated:
    opendesign/context/current.json (active_change, affected_requirements)

变更摘要：
  - 新增需求：<N>（REQ-XXX, ...）
  - 修改需求：<N>（REQ-YYY, ...）
  - 废弃需求：<N>（REQ-ZZZ, ...）
  - 受影响模块：<N>（<module-name>, ...）
```

English next steps:

```
Next steps:
  1. Run /opendesign:impact to analyze the impact scope of this change
  2. Run /opendesign:review to verify consistency after the change
  3. Review the updated REQ text in prd.md and module files
  4. If a Trellis task is active, update its context with the new change record
```

Chinese next steps:

```
下一步建议：
  1. 运行 /opendesign:impact 分析此变更的影响范围
  2. 运行 /opendesign:review 验证变更后文档一致性
  3. 检查 prd.md 和模块文件中的 REQ 文本是否需要进一步调整
  4. 如果有活跃的 Trellis task，更新其 context 引入新变更记录
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  5. (Optional) Trellis detected. Create a task if this change requires development work:
     python3 ./.trellis/scripts/task.py create "Implement <change-summary>"
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| `prd.md` missing | Warn that REQ sections cannot be updated; create change record only; advise user to run `/opendesign:prd` first |
| No `modules/` directory | Note limitation; update `prd.md` and `index.yaml` only; suggest running `/opendesign:discover` |
| No `changes/` directory | Create it (Step 6.1) |
| User's change description is vague | Ask clarifying questions before proceeding (Step 3) |
| Change does not map to any existing REQ | Treat as entirely new; assign the next REQ ID |
| Change would deprecate the last REQ in a module | Warn the user; confirm the module should remain or be removed |
| REQ ID format is non-standard | Normalize to `REQ-NNN` (three-digit zero-padded) |

The key principle: **always read before writing, present the plan for confirmation, never silently overwrite, preserve all content not explicitly changed**.

---

## Later Context Rules

After a change is recorded:

1. The change record in `opendesign/changes/` is the authoritative audit trail.
2. `prd.md` is the current-state document; it reflects the latest agreed requirements.
3. `index.yaml` is the machine-readable index; it must stay in sync with `prd.md`.
4. Always run `/opendesign:impact` after a change to understand the full scope.
5. Always run `/opendesign:review` after a change to catch consistency issues.
6. Refer to the change record filename in Trellis task prd.md for traceability.
