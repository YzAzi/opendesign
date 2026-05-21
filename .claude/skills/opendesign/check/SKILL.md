---
name: check
description: "Project-local fallback for OpenDesign requirement-code drift check. Reads all non-Deprecated REQ files, extracts AC and related_files, scans referenced code paths for implementation evidence, and outputs a coverage report with covered/partial/missing/needs-confirmation status per AC. Read-only -- never modifies files. Use when the plugin skill is unavailable."
---

# OpenDesign Check Fallback

Check requirement-code drift by analyzing whether acceptance criteria (AC) in REQ files are implemented in the actual code. This project-local fallback mirrors the plugin's `opendesign-check` workflow. This is a read-only coverage analysis -- it never modifies files.

Input:

```text
User's optional scope (REQ ID, module name, or code path to focus on)
Plus existing documents:
  opendesign/index.yaml
  opendesign/requirements/REQ-NNN-<slug>.md  (all non-Deprecated)
  Actual code at paths referenced by related_files
```

Output:

```text
Per-REQ+AC coverage report:
  - Status: covered | partial | missing | needs-confirmation
  - Evidence: code location(s) or reason for missing
  - Missing items: what's not implemented yet
  - Suggested follow-up: next actions to close the gap
```

Rules:
- **Read-only**: never modify any file. Only produce a report.
- Read all REQ files in `opendesign/requirements/` that are NOT `status: Deprecated`.
- For each REQ, extract acceptance criteria from the `## Acceptance Criteria` section.
- Extract `related_files` from YAML frontmatter to identify code paths to scan.
- For each AC, scan the referenced code files for evidence of implementation.
- Classify each AC: covered (code clearly implements it), partial (code exists but incomplete), missing (no code found), needs-confirmation (ambiguous -- requires human judgment).
- Every AC must have: status, evidence, missing items (if not covered), suggested follow-up.
- If the user specifies a scope (REQ ID, module, or path), limit analysis to that scope.
- Do not run tests, do not suggest code changes, do not check REQ status consistency.
- Always produce a report, even if all ACs are covered.
- Do not silently fail -- always produce a report with reasoning.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to check for REQ files:

```bash
ls opendesign/requirements/ 2>/dev/null | wc -l
```

If 0: "No REQ files found in `opendesign/requirements/`. Run `/opendesign:prd` to generate requirements first." Stop.

---

## Step 2: Determine Check Scope

### 2.1 User-Specified Scope

If the user provides a scope:
- **REQ ID** (e.g., `REQ-003`): only check that specific REQ.
- **Module name** (e.g., `auth`): check all REQs assigned to that module (via `index.yaml` or REQ frontmatter `module` field).
- **Code path** (e.g., `src/auth/`): check all REQs whose `related_files` match that path.

### 2.2 Default: All Non-Deprecated REQs

If no scope is specified, check ALL REQ files that are not Deprecated:

```bash
for f in opendesign/requirements/REQ-*.md; do
  status=$(grep -A1 '^status:' "$f" 2>/dev/null | tail -1 | xargs)
  if [ "$status" != "Deprecated" ]; then
    echo "$f"
  fi
done
```

If the grep-based filter is unreliable (e.g., multi-line YAML), read each file's frontmatter explicitly and check the `status` field.

---

## Step 3: Read REQ Data

### 3.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract:
- `modules` list (name, paths, requirements, depends_on) -- for cross-referencing code paths and module assignments.
- `requirements` list (id, title, module, status, priority) -- for quick lookup.

### 3.2 Read All In-Scope REQ Files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each in-scope REQ file:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract from **YAML frontmatter** (between `---` delimiters):
- `id`: REQ identifier (e.g., REQ-001)
- `title`: human-readable title
- `status`: Draft | Confirmed | In-Progress | Done | Deprecated
- `priority`: P0 | P1 | P2 | P3
- `module`: assigned module name
- `related_files`: code file paths or glob patterns (these are the scan targets)
- `depends_on`: REQ IDs this REQ depends on (informational -- if a dependency is missing, this REQ's coverage may be blocked)

Extract from **Markdown body** (after the closing `---`):
- `# REQ-NNN: <title>`: heading
- Description paragraphs: context for understanding the AC
- `## Acceptance Criteria`: each bullet point is one AC to check

### 3.3 Parse Individual ACs

For each REQ file, extract individual acceptance criteria. Each bullet point under `## Acceptance Criteria` is one AC. Assign internal labels like `AC-1`, `AC-2`, etc. for traceability.

Example AC extraction:

```
## Acceptance Criteria

- User can log in with email and password
- Invalid credentials show an error message
- Login rate limiting after 5 failed attempts
```

Becomes:
- AC-1: "User can log in with email and password"
- AC-2: "Invalid credentials show an error message"
- AC-3: "Login rate limiting after 5 failed attempts"

---

## Step 4: Scan Code for AC Coverage

For each REQ, for each AC, scan the code paths listed in `related_files`.

### 4.1 Locate Code Files

For each entry in `related_files`:

```bash
# If it's a specific file path, verify existence
ls <related_file_path> 2>/dev/null && echo "EXISTS" || echo "NOT_FOUND"

# If it's a glob or directory pattern, list matching files
find <related_files_pattern> -type f 2>/dev/null | head -50
```

**Important**: Respect `.gitignore` -- skip `node_modules/`, `.venv/`, `__pycache__/`, `dist/`, `build/`, `.next/`, `target/` etc. Only scan source files.

### 4.2 Read Code Files

For each located code file, read its content:

```bash
cat <code-file>
```

Look for implementation evidence matching each AC. What to look for depends on the AC's nature:

| AC Type | What to Look For |
|---------|-----------------|
| User-facing behavior | Route handlers, controller methods, UI component names |
| Data processing | Function names, data transformations, algorithms |
| Validation | Validation functions, schema definitions, type checks |
| Configuration | Config files, environment variables, feature flags |
| Error handling | Try/catch blocks, error types, error response helpers |
| Integration | API clients, SDK usage, external service calls |
| Security | Auth middleware, permission checks, encryption calls |
| Performance | Caching logic, pagination, lazy loading |
| Testing | Test files that validate this AC (supporting evidence, not primary) |

### 4.3 Classify Each AC

For each AC, determine one of four coverage statuses:

**covered** -- The code clearly implements this AC.
- The implementation is unambiguous: function names, comments, or structure directly match the AC's intent.
- Evidence must include: specific file path, function/class name, approximate line number if identifiable.
- Example evidence: "`src/auth/login.ts` -- `authenticateUser()` function at line 45 validates email format and checks password hash"

**partial** -- Code related to this AC exists, but the implementation is incomplete.
- Some parts are implemented, some are not.
- Evidence: what exists (file, function, partial logic).
- Missing items: list specifically what is still needed.
- Example: "`src/auth/sso.ts` has OAuth2 configuration but no SAML provider -- SAML login path is missing"

**missing** -- No code was found that implements this AC in the referenced paths.
- Evidence: describe the search scope and what was looked for, confirming nothing matched.
- Missing items: describe what needs to be built from scratch.
- Example: "Searched `src/export/` and `src/reports/` for CSV export logic -- no matching code found. Entire CSV export pipeline needs to be built."

**needs-confirmation** -- Ambiguous evidence; human judgment is required.
- Use this when: code exists that *might* implement the AC but the relationship is unclear due to naming, indirection, or complexity.
- Evidence: describe the ambiguous code and location.
- Why ambiguous: explain the uncertainty.
- Suggested follow-up: a specific question to ask the module owner.
- Example: "`src/data/format.ts` has a `toDelimitedString()` function that might produce CSV, but the delimiter is configurable and no CSV-specific logic exists. Ask module owner: 'Is `toDelimitedString` intended to support CSV export?'"

### 4.4 Cross-Reference with Depends_on

For each REQ that has `depends_on` entries:
- Check if the dependency REQ's ACs are themselves covered.
- If a dependency REQ's AC is missing or partial, the dependent AC may be blocked.
- Note blocking dependencies in the report: "AC-3 depends on REQ-002 (CSV parser), which has missing ACs."

---

## Step 5: Assemble Coverage Report

### 5.1 Summary Statistics

```
OpenDesign Check Report
=======================
Scope: <all non-Deprecated REQs | REQ-NNN | module: <name> | path: <path>>
Date: <YYYY-MM-DD>

Total REQs checked: <N>
Total ACs checked: <N>
  Covered: <N> (<percentage>%)
  Partial: <N> (<percentage>%)
  Missing: <N> (<percentage>%)
  Needs confirmation: <N> (<percentage>%)

Overall coverage: <percentage>% fully covered
```

### 5.2 Per-REQ Report

For each REQ checked:

```
---
## REQ-NNN: <title>
Status: <status> | Priority: <priority> | Module: <module>
Related files: <list from frontmatter>

AC Coverage:

| # | Acceptance Criterion | Status | Evidence | Missing Items | Follow-up |
|---|---------------------|--------|----------|---------------|-----------|
| AC-1 | <criterion text> | covered | <file:line -- function/class> | - | - |
| AC-2 | <criterion text> | partial | <what exists> | <what's missing> | <suggested action> |
| AC-3 | <criterion text> | missing | <search scope -- nothing found> | <what needs building> | <suggested task> |
| AC-4 | <criterion text> | needs-confirmation | <ambiguous code found> | N/A | <specific question> |

Summary: <N>/<N> covered, <N> partial, <N> missing, <N> needs confirmation
```

For each non-covered AC, the Follow-up column should suggest a concrete next action:
- **Partial**: "Complete the `<specific-feature>` in `<file-path>` -- currently only `<what-exists>` is implemented."
- **Missing**: "Implement `<feature>` -- no code found. Suggested task: `<task-title>`."
- **Needs-confirmation**: "Ask `<module>` module owner: '<specific question>'."

### 5.3 Per-Module Summary

Group REQs by module for a higher-level view:

```
## Module Coverage Summary

| Module | REQs | Total ACs | Covered | Partial | Missing | Needs Conf. | Coverage |
|--------|------|-----------|---------|---------|---------|-------------|----------|
| <module> | REQ-NNN, REQ-NNN | <N> | <N> | <N> | <N> | <N> | <percentage>% |
```

---

## Step 6: Output Next Steps

English:

```
Next steps:
  1. Address <N> missing ACs first -- these represent unimplemented requirements
  2. Review <N> partial ACs -- identify the smallest changes to close gaps
  3. Resolve <N> needs-confirmation items -- ask module owners or read more code
  4. Create Trellis tasks for significant gaps (if .trellis/ exists)
  5. Re-run /opendesign:check after implementing changes to verify coverage
```

Chinese:

```
下一步建议：
  1. 优先处理 <N> 条 missing 的 AC（未实现的需求）
  2. 检查 <N> 条 partial 的 AC，确定补全方案
  3. 解决 <N> 条 needs-confirmation 项，咨询模块负责人
  4. 为重大缺口创建 Trellis task（如果 .trellis/ 存在）
  5. 实现变更后重新运行 /opendesign:check 验证覆盖度
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append suggested task names based on the biggest gaps found:

```
  6. (Optional) Trellis detected. Suggested tasks for top gaps:
     python3 ./.trellis/scripts/task.py create "<suggested-task-title>"
```

List 1-3 task suggestions based on the most significant missing or partial ACs.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| `index.yaml` missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| `prd.md` missing | Continue -- REQ files are sufficient; note that product context is unavailable |
| No `requirements/` directory | Stop, tell user to run `/opendesign:prd` to generate requirements |
| No REQ files in `requirements/` | Stop, report: "No REQ files found. Run `/opendesign:prd` first." |
| All REQs are Deprecated | Report: "All REQs have status: Deprecated. No active requirements to check." |
| Specific REQ not found | Report: "REQ-NNN not found in `opendesign/requirements/`." If user provided the scope. |
| REQ has empty `related_files` | Flag all ACs for this REQ as `needs-confirmation` -- cannot check coverage without code path references |
| REQ has no `## Acceptance Criteria` section | Flag REQ as Warning; skip AC analysis for this REQ |
| `related_files` path does not exist on disk | Flag affected ACs as `needs-confirmation` -- referenced code path does not exist |
| `related_files` glob matches 0 files | Flag affected ACs as `needs-confirmation` -- no matching code files found |
| `related_files` glob matches 100+ files | Warn about large scope; sample key files rather than reading all |
| Individual code file is very large (>2000 lines) | Read key sections only: look for function/class/export declarations, route definitions, and comments that mention relevant keywords |
| Binary or non-text file in related_files | Skip and note: "<file> is binary, skipped." |

The key principle: **read-only, always produce a report with evidence, clearly distinguish between "code that might implement this" (needs-confirmation) and "no code found" (missing). Do not guess -- when in doubt, use `needs-confirmation`. Every AC gets a status, and every non-covered AC gets a concrete follow-up suggestion.**

---

## Later Context Rules

After check completes:

1. Missing and partial ACs should be tracked as gaps -- either new or updated REQ files (via `/opendesign:change`).
2. Needs-confirmation items should be resolved with module owners before re-running check.
3. The check report is a snapshot -- re-run after code changes to verify improvement.
4. If `ownership.yaml` exists, address needs-confirmation items to the relevant module owner.
5. Consider running `/opendesign:impact` if check reveals significant gaps that may cascade.
