---
name: opendesign-check
description: "Check requirement-code drift by analyzing acceptance criteria coverage. Reads all non-Deprecated REQ files from opendesign/requirements/, extracts AC and related_files, then scans referenced code paths to assess implementation status. Outputs a per-REQ+AC coverage report with covered/partial/missing/needs-confirmation status, evidence, missing items, and suggested follow-up. Read-only -- never modifies files. Use when the user runs /opendesign:check or asks to check requirement implementation coverage."
---

# OpenDesign Check

Check requirement-code drift by analyzing whether acceptance criteria (AC) in REQ files are implemented in the actual code. This is a read-only coverage analysis -- it reads REQ files, scans the code paths they reference, and assesses whether each AC is covered by the code. It never modifies files.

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

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init`. Stop.

Check for REQ files:

```bash
ls opendesign/requirements/ 2>/dev/null | wc -l
```

If 0: "No REQ files found. Run `/opendesign:prd` to generate requirements first." Stop.

---

## Step 2: Determine Check Scope

### 2.1 User-Specified Scope

If the user provides a scope:
- REQ ID (e.g., `REQ-003`): only check that REQ.
- Module name (e.g., `auth`): check all REQs assigned to that module.
- Code path (e.g., `src/auth/`): check all REQs with `related_files` matching that path.

### 2.2 Default: All Non-Deprecated REQs

If no scope specified, check ALL REQ files that are not Deprecated:

```bash
for f in opendesign/requirements/REQ-*.md; do
  status=$(grep -A1 '^status:' "$f" | tail -1)
  if [ "$status" != "Deprecated" ]; then
    echo "$f"
  fi
done
```

---

## Step 3: Read REQ Data

### 3.1 Read index.yaml

```bash
cat opendesign/index.yaml
```

Extract module-to-REQ mapping and module paths for cross-referencing.

### 3.2 Read All In-Scope REQ Files

For each in-scope REQ file:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract from YAML frontmatter:
- `id`: REQ ID
- `title`: requirement title
- `status`: current status
- `priority`: P0-P3
- `module`: assigned module
- `related_files`: code paths or glob patterns to scan
- `depends_on`: REQ IDs this depends on (informational for coverage analysis)

Extract from Markdown body:
- `## Acceptance Criteria` section: each list item is one AC
- `## Description` or narrative sections: context for understanding the AC

### 3.3 Parse AC List

For each REQ, extract individual ACs. Each AC is one bullet point under `## Acceptance Criteria`. Assign temporary identifiers like `AC-1`, `AC-2` etc. for traceability in the report.

---

## Step 4: Scan Code for AC Coverage

For each REQ, for each AC, scan the `related_files` code paths for evidence:

### 4.1 Locate Code Files

```bash
# For glob patterns in related_files
find <related_files_pattern> -type f 2>/dev/null
```

If `related_files` is a specific file, just check that file. If it is a directory/glob, list all files within.

### 4.2 Read Code Files

```bash
cat <code-file>
```

Read each referenced code file. Look for:
- Functions/methods whose names or docstrings match the AC intent
- API routes or endpoints that serve the AC's described behavior
- Data models or schemas that implement the AC's described structures
- Config files that enable the AC's described behavior
- Tests that validate the AC's described behavior (tests are supporting evidence, not primary)

### 4.3 Compare Against Each AC

For each AC, determine coverage status:

**covered**: The code contains clear implementation that satisfies the AC.
- Evidence: specific function names, line numbers, or code snippets that implement the AC.
- Example: AC says "user can log in with email" and `src/auth/login.ts` has a `login(email, password)` function with email validation.

**partial**: The code contains some related implementation but does not fully satisfy the AC.
- Evidence: what exists in the code (function names, partial logic).
- Missing items: what is still needed to fully satisfy the AC.
- Example: AC says "user can log in with email and SSO" but code only has email login.

**missing**: No evidence of implementation for this AC was found in the referenced code paths.
- Evidence: describe what was searched and why nothing was found.
- Missing items: what needs to be built.
- Example: AC says "export data as CSV" but no CSV-related code found in referenced paths.

**needs-confirmation**: Ambiguous evidence -- code might implement the AC but human judgment is needed.
- Evidence: the ambiguous code found.
- Why ambiguous: explain what's unclear (unusual naming, indirect implementation, etc.).
- Suggested follow-up: what to ask or check.

### 4.4 Cross-Reference with Depends_on

If an AC references functionality from a dependency REQ (via `depends_on`), note this in the analysis. If the dependency REQ's ACs are themselves missing, the dependent AC may be blocked.

---

## Step 5: Assemble Coverage Report

### 5.1 Summary Statistics

```
Total REQs checked: <N>
Total ACs checked: <N>
  Covered: <N>
  Partial: <N>
  Missing: <N>
  Needs confirmation: <N>
Overall coverage: <percentage>% covered, <percentage>% partial
```

### 5.2 Per-REQ Report

For each REQ, output:

```
## REQ-NNN: <title>
Status: <status> | Priority: <priority> | Module: <module>

| AC | Status | Evidence | Missing Items | Follow-up |
|----|--------|----------|---------------|-----------|
| AC-1 | covered | <evidence -- e.g., src/auth/login.ts:45 login() function> | - | - |
| AC-2 | partial | <what exists> | <what's missing> | <suggested action> |
| AC-3 | missing | <search description> | <what needs building> | <suggested task> |
| AC-4 | needs-confirmation | <ambiguous evidence> | N/A | <question to resolve> |
```

For each non-covered AC, provide a suggested follow-up:
- **Partial**: Identify the specific gap and suggest the smallest change to close it.
- **Missing**: Suggest creating a Trellis task or new REQ to implement the AC.
- **Needs-confirmation**: Formulate a specific question for the relevant module owner.

### 5.3 Per-Module Summary

Group REQs by module for a module-level view:

```
## Module: <module-name>
REQs: REQ-NNN, REQ-NNN
AC coverage: <N>/<N> covered, <N> partial, <N> missing
```

---

## Step 6: Output Next Steps

```
Next steps:
  1. Address missing ACs first -- these represent unimplemented requirements
  2. Review partial ACs -- identify the smallest changes to close gaps
  3. Resolve needs-confirmation items -- ask module owners or read more code
  4. Create Trellis tasks for significant gaps (if .trellis/ exists)
  5. Re-run /opendesign:check after implementing changes to verify coverage
```

### Trellis Detection

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append suggested task creation for significant gaps:

```
  6. (Optional) Trellis detected. Suggested tasks for gaps:
     python3 ./.trellis/scripts/task.py create "implement-<AC-description>"
```

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, suggest `/opendesign:init` |
| `index.yaml` missing | Stop, suggest `/opendesign:init` |
| No `requirements/` directory | Stop, suggest `/opendesign:prd` |
| No REQ files (empty requirements/) | Stop, suggest `/opendesign:prd` |
| All REQs are Deprecated | Report: "All REQs are Deprecated. No active requirements to check." |
| REQ has no `related_files` | Flag ACs as `needs-confirmation` -- cannot check coverage without code paths |
| `related_files` path not found on disk | Flag ACs as `needs-confirmation` -- referenced code does not exist |
| REQ has no `## Acceptance Criteria` section | Flag REQ as Warning, skip AC analysis for this REQ |
| `related_files` is a glob that matches no files | Flag as `needs-confirmation` -- no code to scan |
| Large code files (>2000 lines) | Sample key sections (function signatures, class names, route definitions) rather than full read |

The key principle: **read-only, always produce a report with evidence, clearly distinguish between "code that might implement this" (needs-confirmation) and "no code found" (missing). Do not guess -- when in doubt, use `needs-confirmation`.**
