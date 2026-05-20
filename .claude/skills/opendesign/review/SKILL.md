---
name: review
description: "Project-local fallback for OpenDesign requirement review. Audits opendesign/prd.md, modules/*.md, and index.yaml for consistency and completeness. Read-only -- never modifies files. Use when the plugin skill is unavailable."
---

# OpenDesign Review Fallback

Review all existing requirement documents in `opendesign/` for quality, consistency, and completeness. This is a read-only audit command -- it never modifies files. This project-local fallback mirrors the plugin's `opendesign-review` workflow.

Input:

```text
opendesign/prd.md
opendesign/index.yaml
opendesign/modules/*.md
```

Output:

```
Structured issue report with:
  - Severity: Error | Warning | Info
  - Location: file + section/line reference
  - Description: what the issue is
  - Fix suggestion: how to resolve it
```

Rules:
- **Read-only**: never modify any file. Only produce a report.
- Check all documents that exist; skip checks for files that do not exist.
- Every issue must have a severity, location, description, and fix suggestion.
- Summarize counts by severity at the top of the report.
- Do not silently fail -- always produce a report, even if no issues found.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Load All Documents

### 2.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract:
- `requirements` list (id, title, module, status, priority)
- `modules` list (name, description, owners, paths, requirements, depends_on)
- `updated` field

### 2.2 Read PRD

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

If `PRD_EXISTS`, read fully. Note:
- All `### REQ-NNN` headings
- REQ status and priority values
- Module references in REQ headers
- Acceptance criteria presence
- Overall structure (Goal, Requirements, Modules, etc.)

If `PRD_MISSING`: Note as Info-level issue.

### 2.3 Read Module Files

```bash
ls opendesign/modules/ 2>/dev/null
```

For each module file found:

```bash
cat opendesign/modules/<module-name>.md
```

Extract:
- Module name (should match filename)
- Referenced REQ IDs
- Dependencies on other modules
- Description presence

---

## Step 3: Run Consistency Checks

### 3.1 REQ ID Consistency

Check cross-file REQ ID consistency:

| Check | How | Severity |
|-------|-----|----------|
| REQ in `index.yaml` but not in `prd.md` | Compare requirements list vs PRD headings | Warning |
| REQ in `prd.md` but not in `index.yaml` | Compare PRD headings vs requirements list | Warning |
| REQ referenced in `modules/*.md` but not defined in `prd.md` | Scan module Requirements sections vs PRD | Error |
| REQ defined in `prd.md` but not assigned to any module | Check PRD REQ module field vs index modules | Warning |
| Duplicate REQ IDs | Scan for repeated `REQ-NNN` patterns | Error |
| REQ ID format violations | Check for non-standard REQ ID patterns | Warning |

### 3.2 Module Reference Validity

| Check | How | Severity |
|-------|-----|----------|
| Module in `index.yaml` but no corresponding `modules/<name>.md` | Compare modules list vs directory listing | Warning |
| Module file exists but not registered in `index.yaml` | Compare directory listing vs modules list | Warning |
| Module dependency references a module not in `index.yaml` | Check `depends_on` entries vs known modules | Error |
| Module referenced in `prd.md` REQ header but module not in `index.yaml` | Check PRD module fields vs index | Error |

### 3.3 Status and Priority Values

Check values are within valid ranges:

| Field | Valid Values |
|-------|--------------|
| Status | Draft, Confirmed, In-Progress, Done, Deprecated |
| Priority | P0, P1, P2, P3 |

| Check | How | Severity |
|-------|-----|----------|
| REQ status not in valid range | Check each REQ's Status field | Warning |
| REQ priority not in valid range | Check each REQ's Priority field | Warning |
| REQ has Confirmed or In-Progress status but no module assigned | Check status vs module field | Info |
| REQ has Done status but acceptance criteria not checked | May not be detectable -- note as Info reminder | Info |

### 3.4 Cross-File Reference Integrity

| Check | How | Severity |
|-------|-----|----------|
| Module file references a non-existent module in Dependencies | Verify dependency names against known modules | Error |
| Module file References section lists a REQ not in `prd.md` | Verify REQ IDs against PRD | Error |
| Module filename does not match its `# Module: <name>` heading | Compare filename (without .md) vs heading text | Warning |
| Module file missing required sections (Description, Requirements, Dependencies, Files) | Check for section headings | Warning |
| Module file Description is empty or placeholder | Check Description content | Info |

### 3.5 PRD Structural Checks

| Check | How | Severity |
|-------|-----|----------|
| PRD missing a Goal/产品目标 section | Check for section heading | Warning |
| PRD missing a Requirements/功能需求 section | Check for section heading | Error |
| PRD has REQs without acceptance criteria | Scan each REQ for Acceptance Criteria subheading | Warning |
| PRD has REQs without a description | Check REQ sections have content between heading and Acceptance Criteria | Info |
| PRD has empty sections | Scan for consecutive headings or short sections | Info |

---

## Step 4: Output Structured Report

Format the report as follows:

```
OpenDesign Review Report
=========================
Date: <today>
Files reviewed: prd.md, index.yaml, modules/<name>.md, ...

Summary:
  Errors:   <N>
  Warnings: <N>
  Info:     <N>

---

## Errors (must fix)

### [ERROR] <short title>
  Location:  <file>, <section>
  REQ ID:    REQ-NNN (or N/A)
  Description: <what the issue is>
  Fix:       <how to resolve>

### [ERROR] <short title>
  Location:  <file>, <section>
  ...

---

## Warnings (should fix)

### [WARNING] <short title>
  Location:  <file>, <section>
  REQ ID:    REQ-NNN (or N/A)
  Description: <what the issue is>
  Fix:       <how to resolve>

---

## Info (consider fixing)

### [INFO] <short title>
  Location:  <file>, <section>
  REQ ID:    REQ-NNN (or N/A)
  Description: <what the issue is>
  Fix:       <how to resolve>

---
```

If no issues found at all:

```
OpenDesign Review Report
=========================
Date: <today>
Files reviewed: prd.md, index.yaml, modules/<name>.md, ...

Summary:
  Errors:   0
  Warnings: 0
  Info:     0

All checks passed. No issues found in the requirement documents.
```

---

## Step 5: Output Next Steps

English:

```
Next steps:
  1. Fix all Errors before proceeding with development
  2. Address Warnings to improve requirement quality
  3. Re-run /opendesign:review after making changes to verify fixes
  4. When the PRD is clean, run /opendesign:advise to evaluate new requirement ideas
```

Chinese:

```
下一步建议：
  1. 修复所有 Error 级别问题后再继续开发
  2. 处理 Warning 级别问题以提高需求文档质量
  3. 修改后重新运行 /opendesign:review 验证修复
  4. PRD 审查通过后，运行 /opendesign:advise 评估新的需求想法
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair; cannot review without index |
| `prd.md` missing | Report as Info issue; continue reviewing other files |
| No `modules/` directory | Skip module-specific checks; note as Info |
| `prd.md` in unknown format (no REQ IDs found) | Report as Warning; run structural checks only |
| All files clean | Report success explicitly -- "All checks passed" |

The key principle: **read-only, always produce a report, every issue must include severity, location, description, and fix suggestion**.

---

## Later Context Rules

After review completes:

1. Errors block further development -- fix them before implementing requirements.
2. Warnings indicate quality gaps -- address them to maintain document reliability.
3. A clean review report is the prerequisite for running `/opendesign:advise` or `/opendesign:change`.
4. Run `/opendesign:review` after any document change to catch regressions.
