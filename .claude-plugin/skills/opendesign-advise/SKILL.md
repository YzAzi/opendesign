---
name: opendesign-advise
description: "Evaluate a proposed requirement change idea for feasibility and impact. Reads REQ files from opendesign/requirements/, prd.md, modules/*.md, and index.yaml to assess the idea. Produces a structured assessment report with Feasibility, Impact Scope, Recommended Approach, and Alternatives. Read-only -- never modifies files. Use when the user runs /opendesign:advise or asks to evaluate a requirement change idea."
---

# OpenDesign Advise

Evaluate a user's proposed requirement change idea for feasibility, impact, and fit with existing architecture. This is a read-only assessment command -- it never modifies files.

Input:

```text
User's change idea (natural language description)
Plus existing documents:
  opendesign/requirements/REQ-NNN-<slug>.md
  opendesign/prd.md
  opendesign/index.yaml
  opendesign/modules/*.md
```

Rules:
- **Read-only**: never modify any file. Only produce an assessment report.
- The user provides the change idea via natural language description.
- Analyze the idea against existing REQs, modules, and dependencies.
- Never recommend changes that violate existing constraints without flagging the conflict.
- If the idea is not feasible as stated, explain why and suggest alternatives.
- If the idea needs clarification, ask the user specific questions.
- Distinguish from `/opendesign:review`: review examines existing docs for quality; advise evaluates a new idea for feasibility.

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init`. Stop.

---

## Step 2: Understand the Change Idea

Restate for confirmation.

---

## Step 3: Load Existing Context

### 3.1 Read index.yaml

### 3.2 Read REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For related REQs: read YAML frontmatter (id, title, status, priority, module, depends_on, related_files) and Markdown body (description, acceptance criteria).

### 3.3 Read PRD

### 3.4 Read Related Module Files

---

## Step 4: Analyze the Change

### 4.1 Identify Affected Elements

```
Affected REQs:
  - REQ-NNN: <title> -- <how affected>
    Source: opendesign/requirements/REQ-NNN-<slug>.md

Affected Modules:
  - <module-name> -- <why>

Affected Files (from index.yaml paths and REQ related_files):
  - <path> -- <module>
```

### 4.2 Feasibility Assessment

### 4.3 Impact Scope

```
Documentation impacts:
  - REQ file: opendesign/requirements/REQ-NNN-<slug>.md
  - prd.md: REQ overview table update
  - modules/*.md: affected module file updates
```

### 4.4 Alternatives

### 4.5 Risks and Open Questions

---

## Step 5: Output Assessment Report

Full assessment report with Feasibility, Conflicts, Affected Elements (with REQ file paths), Impact Scope, Recommended Approach, Alternatives, Risks, Open Questions.

---

## Step 6: Output Next Steps

Note that `/opendesign:change` will auto-run impact analysis.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, suggest `/opendesign:init` |
| `index.yaml` missing | Stop, suggest `/opendesign:init` |
| `prd.md` missing | Warn; assess from modules and index |
| No `requirements/` directory | Warn REQ detail missing; suggest `/opendesign:prd` |
| No `modules/` directory | Assess from REQ files, prd.md, and index only |

The key principle: **read-only assessment, always explain reasoning. REQ files are canonical for requirement details.**
