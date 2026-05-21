---
name: opendesign-review
description: "Review existing requirement documents for quality, consistency, and completeness. Reads opendesign/requirements/REQ-NNN-<slug>.md files, prd.md, modules/*.md, and index.yaml to produce a structured issue report with severity levels (Error/Warning/Info). Read-only -- never modifies files. Use when the user runs /opendesign:review or asks to audit requirement quality."
---

# OpenDesign Review

Review all existing requirement documents in `opendesign/` for quality, consistency, and completeness. This is a read-only audit command -- it never modifies files.

Input:

```text
opendesign/requirements/REQ-NNN-<slug>.md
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

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init`. Stop.

---

## Step 2: Load All Documents

### 2.1 Read index.yaml

### 2.2 Read REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ file: extract YAML frontmatter (id, title, status, priority, module, depends_on, related_files, created, updated, owner_override) and Markdown body (description, acceptance criteria).

### 2.3 Read PRD

Note REQ Overview table, product-level sections, Module Overview table.

### 2.4 Read Module Files

---

## Step 3: Run Consistency Checks

### 3.1 REQ ID Consistency

| Check | How | Severity |
|-------|-----|----------|
| REQ in `index.yaml` but no REQ file in `requirements/` | Compare lists | Warning |
| REQ file exists but not in `index.yaml` | Compare files vs list | Warning |
| REQ referenced in `modules/*.md` but no REQ file exists | Scan module REQ refs vs `requirements/` | Error |
| REQ file exists but not assigned to any module | Check module field vs index | Warning |
| Duplicate REQ IDs across files | Scan filenames | Error |
| REQ in `prd.md` overview table but no REQ file | Compare table vs files | Error |
| REQ file exists but not in `prd.md` overview | Compare files vs table | Warning |

### 3.2 REQ File Frontmatter Validity

| Check | How | Severity |
|-------|-----|----------|
| Missing required frontmatter fields (id, title, status, priority, module) | Check each file | Error |
| Invalid status/priority values | Check against valid ranges | Warning |
| Missing created/updated dates | Check date fields | Warning |
| updated older than created | Compare | Error |
| owner_override not null | Info | Info |
| Malformed YAML frontmatter | Parse | Error |
| No acceptance criteria | Check for `## Acceptance Criteria` | Warning |

### 3.3-3.6: Module Reference Validity, Status/Priority, Cross-File Integrity, PRD Structural Checks

Standard checks adapted for REQ file structure. Added: detect old-style `### REQ-NNN` chapters in prd.md as Warning. Check `depends_on` references in REQ frontmatter against known REQ IDs as Error.

---

## Step 4: Output Structured Report

Standard report format with Errors, Warnings, Info sections.

---

## Step 5: Output Next Steps

Standard next steps.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, suggest `/opendesign:init` |
| `index.yaml` missing | Stop, suggest `/opendesign:init` |
| `prd.md` missing | Report as Info; continue |
| No `modules/` directory | Skip module checks; note as Info |
| No `requirements/` directory | Report as Warning; suggest `/opendesign:prd` |
| `prd.md` uses old embedded-REQ format | Report as Warning; suggest `/opendesign:migrate` |
| No REQ files (fresh project) | Report as Info; suggest `/opendesign:prd` |

The key principle: **read-only, always produce a report, every issue must include severity, location, description, and fix suggestion. REQ files in `requirements/` are the canonical source.**
