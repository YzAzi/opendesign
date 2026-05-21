---
name: advise
description: "Project-local fallback for OpenDesign change idea assessment. Evaluates a proposed requirement change for feasibility and impact. Reads REQ files from opendesign/requirements/, prd.md, modules/*.md, and index.yaml. Read-only -- never modifies files. Use when the plugin skill is unavailable."
---

# OpenDesign Advise Fallback

Evaluate a user's proposed requirement change idea for feasibility, impact, and fit with existing architecture. This is a read-only assessment command -- it never modifies files. This project-local fallback mirrors the plugin's `opendesign-advise` workflow.

Input:

```text
User's change idea (natural language description)
Plus existing documents:
  opendesign/requirements/REQ-NNN-<slug>.md
  opendesign/prd.md
  opendesign/index.yaml
  opendesign/modules/*.md
```

Output:

```
Structured assessment report:
  - Feasibility: Is the change consistent with existing architecture?
  - Conflicts: Any conflicts with existing REQs, modules, or constraints?
  - Impact Scope: Which modules/REQs/files would be affected?
  - Recommended Approach: How to implement the change
  - Alternatives: Alternative approaches (if applicable)
  - Risks: Risks and open questions
```

Rules:
- **Read-only**: never modify any file. Only produce an assessment report.
- The user provides the change idea via natural language description.
- Analyze the idea against existing REQs, modules, and dependencies.
- Never recommend changes that violate existing constraints without flagging the conflict.
- If the idea is not feasible as stated, explain why and suggest alternatives.
- If the idea needs clarification, ask the user specific questions.
- Distinguish between this command (advise) and `/opendesign:review` (review): review examines existing docs for quality; advise evaluates a new idea for feasibility.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Understand the Change Idea

The user describes their change idea in natural language. Before diving into analysis, restate your understanding of the idea back to the user for confirmation:

```
I understand your proposed change as:

  <restated change in structured form>

Is this correct? If not, please clarify:

- What exactly should be added, modified, or removed?
- Which modules or functionality areas are involved?
- What is the motivation or trigger for this change?
```

Wait for user confirmation before proceeding.

---

## Step 3: Load Existing Context

### 3.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract:
- `requirements` list (id, title, module, status, priority)
- `modules` list (name, description, owners, paths, requirements, depends_on)

### 3.2 Read REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For REQ files that may be related to the change idea, read them:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract from YAML frontmatter and Markdown body:
- REQ ID, title, status, priority, module
- depends_on, related_files
- Description text and acceptance criteria

### 3.3 Read PRD

```bash
cat opendesign/prd.md 2>/dev/null && echo "PRD_EXISTS" || echo "PRD_MISSING"
```

If `PRD_EXISTS`, read fully. Note:
- Overall product goal and constraints
- REQ Overview table
- Out of scope items

### 3.4 Read Related Module Files

Based on the change idea, identify which modules are likely affected. Read those module files:

```bash
cat opendesign/modules/<affected-module>.md
```

Also read modules that depend on or are depended upon by the affected modules.

---

## Step 4: Analyze the Change

### 4.1 Identify Affected Elements

Map the change idea to concrete elements:

```
Affected REQs:
  - REQ-NNN: <title> -- <how it would be affected (created/modified/deprecated)>
    Source: opendesign/requirements/REQ-NNN-<slug>.md
  - REQ-NNN: <title> -- <how it would be affected>

Affected Modules:
  - <module-name> -- <why it is affected>
  - <module-name> -- <why it is affected>

Affected Files (code paths from index.yaml and REQ file related_files):
  - <path pattern> -- <module>
  - <path pattern> -- <module>
```

### 4.2 Feasibility Assessment

Evaluate whether the change is feasible within the existing architecture:

| Check | Question |
|-------|----------|
| Consistency | Does the change align with the product goal stated in `prd.md`? |
| Non-conflict | Does it conflict with any existing REQ or module boundary? |
| Scope fit | Is it within MVP scope, or should it be deferred? |
| Constraint compliance | Does it violate any Out of Scope items or constraints? |
| Dependency chain | Would it break existing module dependencies? |

If conflicts are found, describe each conflict:
- Which REQ or module conflicts
- Why it conflicts
- Whether the conflicting element should be modified or the change idea adapted

### 4.3 Impact Scope

Detail the full impact scope:

```
Direct impacts:
  - REQ-NNN: would need to be created/modified/deprecated
  - REQ file: opendesign/requirements/REQ-NNN-<slug>.md would be created/updated
  - module/<name>.md: would need description/requirements/dependencies updated
  - index.yaml: requirements and modules entries would change
  - prd.md: REQ overview table would need updating

Cascading impacts (modules that depend on affected modules):
  - <module-name> depends on <affected-module> -- may need <specific change>

Test impacts:
  - Tests for REQ-NNN would need to be created/updated
  - Tests for <module> would need to be updated

Documentation impacts:
  - REQ file: opendesign/requirements/REQ-NNN-<slug>.md
  - prd.md: REQ overview table update
  - modules/*.md: affected module file updates
  - context/current.json: manifest updates
```

### 4.4 Alternatives

If applicable, present alternative approaches:

```
Recommended approach: <description>
  Pros: <list>
  Cons: <list>

Alternative A: <description>
  Pros: <list>
  Cons: <list>
  When to choose: <scenario>

Alternative B: <description>
  Pros: <list>
  Cons: <list>
  When to choose: <scenario>
```

If no reasonable alternatives exist, state: "No clear alternatives -- the proposed approach is the most direct path."

### 4.5 Risks and Open Questions

List risks:

```
Risks:
  - <risk description> -- Likelihood: <High|Medium|Low>, Impact: <High|Medium|Low>
  - <risk description> -- Likelihood: <High|Medium|Low>, Impact: <High|Medium|Low>

Open questions that need user input:
  - <question 1>
  - <question 2>
```

---

## Step 5: Output Assessment Report

Format the full assessment as follows:

```
OpenDesign Advise Assessment
=============================
Change idea: <user's change idea summary>

---

## Feasibility

<2-4 sentence overall feasibility assessment>

Feasibility: <Feasible|Feasible with adjustments|Not recommended|Not feasible>

---

## Conflicts Detected

<If conflicts found, list each:>

- **Conflict with REQ-NNN**: <description>
  Resolution: <suggested resolution>

<If no conflicts:>
No conflicts detected with existing REQs, modules, or constraints.

---

## Affected Elements

REQs:
  - REQ-NNN (new/modify/deprecate): <how affected>
    Current file: opendesign/requirements/REQ-NNN-<slug>.md

Modules:
  - <module-name>: <how affected>

Cascading impacts:
  - <module-name>: <how affected via dependency>

---

## Impact Scope

| Area | Impact | Details |
|------|--------|---------|
| REQs | <N> REQs affected | <summary> |
| Modules | <N> modules affected | <summary> |
| Code paths | <N> paths affected | <summary> |
| Tests | <N> new/updated tests | <summary> |
| Docs | <N> files to update | <summary> |

---

## Recommended Approach

<detailed description of the recommended implementation path>

---

## Alternatives

<alternative approaches, or "No clear alternatives" if none>

---

## Risks

<risk list>

---

## Open Questions

<questions for the user>
```

---

## Step 6: Output Next Steps

English:

```
Next steps:
  1. Review the assessment and confirm whether to proceed
  2. If proceeding, run /opendesign:change to create a change record for this idea
  3. The change record will include: requirement diff, impact analysis (auto-run), and suggested tasks
  4. If the idea needs refinement, run /opendesign:advise again with the refined idea
```

Chinese:

```
下一步建议：
  1. 检查评估报告并确认是否继续
  2. 如果继续，运行 /opendesign:change 为此想法创建变更记录
  3. 变更记录将包含：需求 diff、自动运行的影响分析和建议任务
  4. 如果想法需要调整，修改后重新运行 /opendesign:advise
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair; cannot advise without context |
| `prd.md` missing | Warn that assessment is based on limited context (modules and index only); advise the user to run `/opendesign:prd` first |
| No `modules/` directory | Assess based on REQ files, `prd.md`, and `index.yaml` only; note that module-level impact is approximate |
| No `requirements/` directory or no REQ files | Warn that REQ-level detail is missing; advise user to run `/opendesign:prd` |
| User's idea is too vague | Ask clarifying questions before proceeding (Step 2) |
| Change idea affects no known REQ or module | Note that the change is entirely new; assess as a new feature proposal rather than a modification |
| Change idea conflicts with core product goal | Report as "Not recommended" and explain the conflict |

The key principle: **read-only assessment, always explain the reasoning, let the user decide whether to proceed to `/opendesign:change`. REQ files are the canonical source for requirement details.**

---

## Later Context Rules

After the advise assessment:

1. The assessment is advisory -- the user decides whether to proceed.
2. If proceeding, the next logical step is `/opendesign:change` to create a formal change record.
3. The change command will auto-run impact analysis and append it to the change record.
4. If the user refines the idea based on the assessment, run `/opendesign:advise` again with the refined idea.
5. Do not skip directly to modifying files -- always go through `/opendesign:change`.
