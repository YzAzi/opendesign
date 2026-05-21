---
name: opendesign-impact
description: "Analyze the impact scope of a requirement or code change. Reads index.yaml, REQ files from opendesign/requirements/ (related_files and depends_on), modules/*.md, and change records to build a dependency graph, then identifies affected REQs, modules, and files. Produces a structured impact report with direct impacts (L1), cascading impacts (L2-L5), and risk levels. Read-only -- never modifies files. Use when the user runs /opendesign:impact or asks to analyze change impact."
---

# OpenDesign Impact

Analyze the impact scope of a requirement change or code change. Build a dependency graph from `index.yaml`, REQ file frontmatter (`depends_on`, `related_files`), and `modules/*.md`, then trace which REQs, modules, and files are affected -- both directly (L1) and through cascading dependencies (L2-L5). This is a read-only analysis command -- it never modifies files.

Input:

```text
User's change context (natural language, REQ ID, or code path)
Plus existing documents:
  opendesign/index.yaml
  opendesign/requirements/REQ-NNN-<slug>.md
  opendesign/modules/*.md
  opendesign/prd.md (if exists)
  opendesign/changes/<record>.md (if user references a specific change)
```

Rules:
- **Read-only**: never modify any file. Only produce a report.
- Build the dependency graph from `index.yaml` module `depends_on` entries AND REQ file frontmatter `depends_on` fields.
- Read `related_files` from REQ file frontmatter for code path impact analysis.
- Distinguish between direct impacts (L1) and cascading impacts (L2-L5).
- Assign risk levels (Low/Medium/High) to each impact path.
- If no change context specified, analyze most recent change record.
- If no change records exist, ask user to provide context.

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init`. Stop.

---

## Step 2: Determine Change Context

User-provided context, auto-detect from changes directory, or ask user.

---

## Step 3: Read Dependency Data

### 3.1 Read index.yaml

Extract modules (with `depends_on`) and requirements from index.

### 3.2 Read REQ Files for depends_on and related_files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each affected REQ file, extract from YAML frontmatter:
- `depends_on`: REQ IDs this REQ depends on (for REQ-level dependency analysis)
- `related_files`: Code file paths or glob patterns (for code path impact analysis)
- `module`: Module assignment
- `status`, `priority`: for risk assessment

### 3.3 Build Dependency Graph

**Module-level** (from index.yaml modules `depends_on`) and **REQ-level** (from REQ file frontmatter `depends_on`). Build reverse maps: `dependents_of[module]` and `req_dependents_of[req_id]`.

### 3.4 Read Affected Module Files

### 3.5 Read Affected REQ Files

### 3.6 Read PRD (if exists)

---

## Step 4: Analyze Direct Impacts

### 4.1 Directly Affected REQs

Include `related_files` and `depends_on` from frontmatter.

### 4.2 Directly Affected Modules

### 4.3 Directly Affected Code Paths

Include paths from both `index.yaml` module paths and REQ file `related_files`.

---

## Step 5: Analyze Cascading Impacts

Trace through module-level and REQ-level dependency graphs. L1-L5 impact radius.

---

## Step 6: Assess Risk Levels

Add REQ-level `depends_on` chain depth as a risk factor.

| Risk Factor | Low | Medium | High |
|-------------|-----|--------|------|
| REQ status | Draft | Confirmed | In-Progress |
| Module dependents | 0 | 1-2 | 3+ |
| REQ priority | P3 | P2 | P0-P1 |
| Cross-module scope | Single | 2-3 | 4+ |
| New AC added | No | Modified | New |
| REQ-level deps | 0 | 1 | 2+ |

---

## Step 7: Analyze Test Impact

---

## Step 8: Output Structured Impact Report

Full report with REQ-level dependency relation table included.

---

## Step 9: Output Next Steps

---

### Trellis Detection

Standard detection.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, suggest `/opendesign:init` |
| `index.yaml` missing | Stop, suggest `/opendesign:init` |
| No `requirements/` directory | Continue without REQ-level data; warn limited |
| No `modules/` directory | Continue without module file analysis |
| No `depends_on` data | Warn; only L1 analysis possible |
| Circular dependency | Report cycle; continue analysis |

The key principle: **read-only, explain analysis chain, assign risk with reasoning. Use REQ file frontmatter (`depends_on`, `related_files`) for richer analysis.**
