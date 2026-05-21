---
name: opendesign-discover
description: "Discover and map project modules from the file tree. Generates opendesign/modules/<module-name>.md for each identified module and updates opendesign/index.yaml. Reads related_files from REQ file frontmatter for module-code path association. Use when the user runs /opendesign:discover or asks to identify project modules."
---

# OpenDesign Discover

Scan the project file tree to identify module boundaries and generate module-level requirement files. This is the first step after `opendesign-init` for projects that need structured module tracking before writing full requirements.

Output:

```text
opendesign/modules/
├── <module-name>.md
├── <module-name>.md
└── ...
```

Updated:

```text
opendesign/index.yaml  (modules section)
```

Rules:
- Never overwrite an existing module file unless the user explicitly approves it.
- Always output best-guess analysis before writing -- let the user confirm or correct.
- For non-standard project structures, mark uncertain modules with `⚠ Uncertain` and ask the user to confirm.
- Module names must be kebab-case.
- Do not silently fail -- always produce a report with reasoning.
- **Discover does NOT generate REQ files.** REQ files are managed by `/opendesign:prd` and `/opendesign:change`.
- **Discover reads `related_files` from REQ file frontmatter** to help build module-code path associations.
- **Discover detects module owners** by running `git log` on module code paths. Owner candidates are presented for user confirmation before writing to `opendesign/ownership.yaml`. Never silently write owner info.

---

## Step 1: Verify Prerequisites

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

If MISSING: suggest `/opendesign:init` first. Stop.

---

## Step 2: Scan Project Structure

### 2.1 Read Existing State

Check for existing modules directory and read `index.yaml`. Record modules already registered.

### 2.2 Read REQ Files for related_files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ file, read the YAML frontmatter and extract `related_files`. These code paths help associate REQs with modules by matching file paths to module directories.

### 2.3-2.7: Detect Project Descriptor, Scan Directories, Check Monorepo, Look for Documentation

Standard project structure scanning as before.

### 2.8 Detect Module Owners (git log)

For each identified module, detect potential owners by checking recent committers:

```bash
git log --format='%an <%ae>' -- <module_path_glob> 2>/dev/null | sort | uniq -c | sort -rn | head -5
```

Check for existing `opendesign/ownership.yaml`:

```bash
cat opendesign/ownership.yaml 2>/dev/null && echo "OWNERSHIP_EXISTS" || echo "OWNERSHIP_NEW"
```

If `OWNERSHIP_EXISTS`, read it and preserve user-edited entries. Only suggest updates for modules whose git log shows a different primary committer.

**Rules**:
- Only suggest owners; NEVER silently write to `ownership.yaml`. User must confirm.
- Format: simple YAML mapping `module-name: "Name <email>"`.
- New modules with no git history: note "No committers found -- assign manually."

---

## Step 3: Classify Modules

Standard classification rules as before. For assigning REQ IDs:

- Read REQ files in `opendesign/requirements/` -- use `module` field and `related_files` for associations.
- Read `index.yaml` requirements list.
- **Discover does NOT generate REQ files.** Set `requirements: []` if no REQs exist and note: "Run `/opendesign:prd` to populate requirements."

---

## Step 4: Output Best-Guess Analysis

Include REQ file associations and owner candidates in the analysis output:
```
REQ file associations found:
  REQ-001 (module: auth, related_files: [src/auth/login.ts]) -> auth module

Owner candidates (from git log):
  auth: Alice <alice@example.com> (12 commits, 75%)
  shared: Charlie <charlie@example.com> (8 commits, 100%)
  dashboard: (no committers -- new module)
```

---

## Step 5: Confirm with User

Include owner confirmation alongside module confirmation. Show detected owner candidates and ask user to confirm or correct. Always wait for explicit user confirmation before writing ownership.yaml.

```
Owner 检测结果（基于 git log）：
  请确认或修改模块负责人：

  auth: Alice <alice@example.com> (12 commits)
  shared: Charlie <charlie@example.com> (8 commits)
  dashboard: (无提交记录 -- 请手动指定负责人)

  确认后将写入 opendesign/ownership.yaml。
```

---

## Step 6: Generate Module Files

Standard template with REQ entries linking to canonical files:
```markdown
## Requirements
- REQ-NNN: <title> (<status>) -- see `opendesign/requirements/REQ-NNN-<slug>.md`
```

---

## Step 7: Update index.yaml

Standard modules section update. Populate `owners` field for each module from confirmed owner assignments.

---

## Step 8: Write ownership.yaml

If user confirmed owner assignments, write `opendesign/ownership.yaml`:

```yaml
# OpenDesign Module Ownership
# Auto-detected from git log and confirmed by user.
# Format: module-name: "Name <email>"
# Updated: <YYYY-MM-DD>

auth: "Alice <alice@example.com>"
shared: "Charlie <charlie@example.com>"
```

Rules:
- **Only write if user explicitly confirmed.** Never write silently.
- Format: simple YAML mapping of `module-name: "Name <email>"`.
- If `ownership.yaml` exists, merge: update confirmed entries, preserve existing entries for unscanned modules.

---

## Step 9: Report Result

Standard report. Include note about REQ file associations used and owner assignments made.

### Trellis Detection

Standard Trellis detection.

---

## Degradation Strategy Reference

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| No `requirements/` directory | Continue without REQ file associations; note that `/opendesign:prd` should be run |
| `git log` returns no results (new project) | Note "No committers found" in owner candidates; skip owner detection for that module |
| User declines all owner confirmations | Do not write `ownership.yaml`; note in report |
| (other scenarios as before) | |

---

## Later Context Rules

1. Read `opendesign/index.yaml` first for the module topology.
2. Read `opendesign/modules/<module-name>.md` when working on a specific module.
3. Read `opendesign/requirements/REQ-NNN-<slug>.md` for full requirement text (canonical source).
4. Read `opendesign/prd.md` for product context and REQ overview.
5. Cross-module work should check dependent modules' files.
6. Module files bridge high-level REQs (REQ files) and implementation details (code paths).
7. Read `opendesign/ownership.yaml` to identify module owners for questions and code review.
