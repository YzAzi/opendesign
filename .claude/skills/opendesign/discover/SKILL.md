---
name: discover
description: "Project-local fallback for OpenDesign module discovery. Scans the file tree, identifies module boundaries, and generates opendesign/modules/<module-name>.md files when the plugin skill is unavailable. Reads related_files from REQ files for module-code path associations."
---

# OpenDesign Discover Fallback

Scan the project file tree to identify module boundaries and generate module-level requirement files. This project-local fallback mirrors the plugin's `opendesign-discover` workflow.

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

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Scan Project Structure

### 2.1 Read Existing State

```bash
test -d opendesign/modules && echo "MODULES_DIR_EXISTS" || echo "MODULES_DIR_MISSING"
```

```bash
ls opendesign/modules/ 2>/dev/null
```

Read `opendesign/index.yaml` to see if modules are already registered:

```bash
cat opendesign/index.yaml
```

Record which modules already exist so you can avoid overwriting them.

### 2.2 Read REQ Files for related_files

```bash
ls opendesign/requirements/ 2>/dev/null
```

For each REQ file found, read the frontmatter to extract `related_files`:

```bash
cat opendesign/requirements/REQ-NNN-<slug>.md
```

Extract the `related_files` field from the YAML frontmatter. These code paths can help associate REQs with modules by matching file paths to module directories. Use these associations when assigning REQ IDs to modules (Step 3).

For example, if `REQ-001` has `related_files: [src/auth/login.ts, src/auth/session.ts]`, and an `auth` module covers `src/auth/**`, then REQ-001 should be assigned to the `auth` module.

### 2.3 Detect Project Descriptor

Determine what kind of project this is:

```bash
ls package.json Cargo.toml go.mod pyproject.toml Makefile CMakeLists.txt pom.xml build.gradle 2>/dev/null | head -5
```

Read the first 40 lines of any descriptor file found. This reveals:
- Project name and language
- Monorepo workspaces (e.g., `package.json` `workspaces`, `Cargo.toml` `[workspace]` members)
- Explicit package/module boundaries from the build tool

### 2.4 Scan Top-Level Directory

```bash
ls -d */ 2>/dev/null
```

```bash
find . -maxdepth 2 -type d ! -path './.git/*' ! -path './node_modules/*' ! -path './.venv/*' ! -path './__pycache__/*' ! -path './target/*' ! -path './dist/*' ! -path './build/*' ! -path './.next/*' | sort
```

### 2.5 Scan Source Roots

Identify where source code lives:

```bash
# Check common source directories
for d in src lib packages apps modules pkg cmd internal; do
  test -d "$d" && echo "SRC_ROOT: $d" && ls "$d/" 2>/dev/null
done
```

For each source root, list immediate subdirectories. These are candidate modules.

### 2.6 Check for Monorepo Structure

Look for multi-package project signals:

```bash
# Node.js monorepo
test -f package.json && grep -E 'workspaces|workspace' package.json 2>/dev/null

# Rust workspace
test -f Cargo.toml && grep -A 5 '\[workspace\]' Cargo.toml 2>/dev/null

# Go workspace
test -f go.work && cat go.work 2>/dev/null

# Python packages
find . -maxdepth 3 -name '__init__.py' ! -path './.venv/*' 2>/dev/null
```

### 2.7 Look for Existing Documentation

Check for docs that already describe the architecture:

```bash
ls docs/ ARCHITECTURE.md CONTRIBUTING.md CODEBUDDY.md 2>/dev/null
```

If any of these exist, scan them for module names, component descriptions, or architecture diagrams.

### 2.8 Detect Module Owners (git log)

For each identified module, detect potential owners by checking the most recent committers to the module's code paths.

Run git log to get recent committers by email:

```bash
git log --format='%an <%ae>' -- <module_path_glob> 2>/dev/null | sort | uniq -c | sort -rn | head -5
```

Replace `<module_path_glob>` with the module's primary path (e.g., `src/auth/**` or `src/auth/`). If `git log` returns no results (e.g., new module with no commits), note that owner information is unavailable.

For each module, record:
- The top committers (name, email, commit count)
- Whether the committer list is from an existing `opendesign/ownership.yaml` (read it first if it exists)

```bash
cat opendesign/ownership.yaml 2>/dev/null && echo "OWNERSHIP_EXISTS" || echo "OWNERSHIP_NEW"
```

If `OWNERSHIP_EXISTS`, read it and compare with git log results. If ownership.yaml has entries for modules that are no longer found, flag them for review.

**Rules for owner detection**:
- Only suggest owners; do NOT silently write to `ownership.yaml`. User must explicitly confirm.
- If a module has no git history (new project, new module), note "No committers found -- assign manually."
- Deduplicate committers: if the same person appears with different email variations, consolidate under the most recent email.
- The `ownership.yaml` format is a simple mapping: `module-name: "Name <email>"`.
- If ownership.yaml already exists and has entries for current modules, preserve them and only suggest updates for modules that have no owner or where git log shows a different primary committer.

---

## Step 3: Classify Modules

Based on the scan results, classify the project structure:

### Standard Project Signals

A project has a standard structure when any of these are true:
- Clear source roots with well-named subdirectories (`src/auth/`, `src/db/`, `src/api/`)
- Package descriptors that define boundaries (workspace members, multi-module builds)
- Framework conventions visibly followed (e.g., Rails `app/models/`, Next.js `app/` routes)
- Documentation explicitly lists modules or components

### Non-Standard Project Signals

- Flat directory with many files and few subdirectories
- No recognizable build tool or package descriptor
- Files grouped by type rather than feature (e.g., `src/models/`, `src/views/`, `src/controllers/`)
- Everything in one directory without clear boundaries

### Classification Rules

For each candidate directory, decide whether it represents a module:

1. **Is it a source root with sub-features?** If `src/` has clear subdirectories like `auth/`, `billing/`, `dashboard/`, each is a module. The source root itself (`src/`) is NOT a module.

2. **Is it a monorepo package?** Packages listed in workspace members are modules. Each gets its own tracking file.

3. **Is it a clear logical boundary?** Even without tooling, directories named by feature (not by type) are modules. `src/user-management/` is a module; `src/utils/` is not.

4. **Is it shared infrastructure?** Directories like `common/`, `shared/`, `lib/`, `core/` are modules if they have their own internal boundaries or are depended on by other modules.

5. **Is it too small or too generic?** Directories like `src/types/`, `src/constants/`, `src/helpers/` are not modules. They are part of a broader module or shared code.

### Assigning REQ IDs

REQ IDs come from two sources:
1. **REQ files in `opendesign/requirements/`** (the canonical source) -- read frontmatter for module and `related_files` fields.
2. **`opendesign/index.yaml`** -- requirements list with module assignments.

Map each REQ to a module by:
- The `module` field in the REQ file frontmatter
- The `related_files` field in the REQ file frontmatter (match file paths to module source directories)
- The requirement's described domain (auth, billing, etc.)
- The file paths referenced in acceptance criteria

If no REQ files or REQ entries exist yet (fresh init), set `requirements: []` for each module and note: "Run `/opendesign:prd` to populate requirements."

**Discover does NOT generate REQ files.** REQ files are the domain of `/opendesign:prd` and `/opendesign:change`.

### Assigning Dependencies

For each module, list dependencies on other modules:

- If `src/auth/` imports from `src/shared/`, then auth depends on shared.
- If a monorepo package lists another package in its `package.json` dependencies, that's a dependency.
- Do not attempt to scan actual import statements in this step -- rely on directory structure, package descriptors, and documentation.

---

## Step 4: Output Best-Guess Analysis

Before writing any files, output a structured analysis so the user can confirm or correct:

```
Module Discovery Analysis
=========================

Project type: <node/rust/go/python/unknown>
Source roots: src, packages
Confidence: <High|Medium|Low>

REQ file associations found:
  REQ-001 (module: auth, related_files: [src/auth/login.ts]) → auth module
  REQ-002 (module: core, related_files: [src/shared/utils.ts]) → shared module

Identified modules:

  ✓ auth -- src/auth -- requirements: [REQ-001] -- depends: [shared]
    Signal: clear feature directory with auth-specific files
    REQ association: related_files from REQ-001 match src/auth/
    Confidence: High
    Owner candidates (git log): Alice <alice@example.com> (12 commits), Bob <bob@example.com> (3 commits)

  ✓ shared -- src/shared -- requirements: [REQ-002] -- depends: []
    Signal: imported by multiple feature modules
    Confidence: High
    Owner candidates (git log): Charlie <charlie@example.com> (8 commits)

  ⚠ Uncertain dashboard -- src/dashboard -- requirements: [] -- depends: [shared]
    Signal: directory found but contents unclear
    Reason: Directory contains only one file; may be part of another module
    Recommendation: Confirm whether dashboard is a standalone module or part of another module
    Owner candidates (git log): No committers found -- new module

Owner Summary (from git log):
  auth: Alice <alice@example.com> (12 commits) -- 75% of commits
  shared: Charlie <charlie@example.com> (8 commits) -- 100% of commits
  dashboard: (none -- new module)
```

Confidence levels:
- **High**: Clear feature directory, package descriptor, or documented module.
- **Medium**: Reasonable inference from naming conventions but no tooling confirmation.
- **Low**: Best guess from limited signals; needs user confirmation.

Use `⚠ Uncertain` prefix for any module with Low confidence.

---

## Step 5: Confirm with User

After outputting the analysis, ask the user to confirm:

```
以上是自动发现的模块。请确认：
- 是否有不需要的模块？
- 是否有遗漏的模块？
- 依赖关系是否正确？

Owner 检测结果（基于 git log）：
  以下是自动检测的模块负责人。请确认或修改：

  auth: Alice <alice@example.com> (12 commits, 75%)
  shared: Charlie <charlie@example.com> (8 commits, 100%)
  dashboard: (无提交记录 -- 请手动指定负责人)

  确认后将写入 opendesign/ownership.yaml。
  如需修改，请提供正确的负责人名称和邮箱。
```

Wait for the user's response before proceeding to write files.

---

## Step 6: Generate Module Files

For each confirmed module, create `opendesign/modules/<module-name>.md`:

```markdown
# Module: <module-name>

## Description
<one-paragraph description of what this module does>

## Requirements
- REQ-NNN: <title> (<status>) -- see `opendesign/requirements/REQ-NNN-<slug>.md`
- REQ-NNN: <title> (<status>) -- see `opendesign/requirements/REQ-NNN-<slug>.md`
<or "None yet -- run /opendesign:prd to populate" if no REQs>

## Dependencies
- <other-module>: <why this dependency exists>
- <other-module>: <why this dependency exists>

## Files
- <key-file-or-directory>: <role or purpose>
- <key-file-or-directory>: <role or purpose>
```

Rules for the template:
- `## Description`: One paragraph, 2-4 sentences. Derive from the directory name, any README found, and the module's role in the project.
- `## Requirements`: List REQ IDs with one-line summaries and a link to the canonical REQ file. If no REQs exist yet, put "None yet -- run `/opendesign:prd` to populate" as a placeholder.
- `## Dependencies`: List each module this module depends on, with a brief reason. If the module has no dependencies, list "None" or leave empty.
- `## Files`: List 3-8 key files or subdirectories with their roles. Do not list every file -- only the most important ones.

Before creating each file, check if it already exists:

```bash
test -f opendesign/modules/<module-name>.md && echo "EXISTS" || echo "NEW"
```

If `EXISTS`:
- Do NOT overwrite.
- Inform the user: `<module-name>.md already exists. Keep existing or overwrite?`
- Only regenerate with explicit user approval.

If `NEW`:
- Create the file.
- Add it to the `created` list.

---

## Step 7: Update index.yaml

### 7.1 Read Current index.yaml

```bash
cat opendesign/index.yaml
```

### 7.2 Update the modules Section

For each confirmed module, ensure an entry exists in `index.yaml` `modules`:

```yaml
modules:
  - name: <module-name>
    description: <one-line summary>
    owners: []
    paths: [<source-root>/<module>/**]
    requirements: [REQ-NNN, REQ-NNN]
    depends_on: [<other-module>]
```

Rules:
- `name` matches the module file base name (kebab-case).
- `description` is a one-line summary, under 120 characters.
- `owners` is an empty list (can be filled in later from `ownership.yaml`).
- `paths` lists glob patterns for the module's source code directories.
- `requirements` lists REQ IDs. Use `[]` if none yet. Source REQ IDs from REQ file frontmatter and `index.yaml`.
- `depends_on` lists module names. Use `[]` if none.

If a module entry already exists in `index.yaml` and you are not overwriting the module file, do NOT modify the entry (preserve any user edits).

If the `modules` section is missing in `index.yaml`, add it.

### 7.3 Write Updated index.yaml

Write the updated `opendesign/index.yaml`. Preserve all other top-level keys (`version`, `updated`, `requirements`, etc.).

Update the `updated` field to today's date.

### 7.4 Update owners in index.yaml

If the user confirmed owner assignments in Step 5, update the `owners` field for each module entry in `index.yaml`:

```yaml
modules:
  - name: <module-name>
    description: <one-line summary>
    owners: ["Name <email>"]
    paths: [<source-root>/<module>/**]
    requirements: [REQ-NNN, REQ-NNN]
    depends_on: [<other-module>]
```

Populate `owners` from the confirmed assignments. If the user did not confirm an owner for a module, leave `owners: []`.

---

## Step 8: Write ownership.yaml

If the user confirmed owner assignments in Step 5, write `opendesign/ownership.yaml`:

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
- If `ownership.yaml` already exists, read it first. Merge confirmed entries: update modules that were confirmed, preserve existing entries for modules not in the current scan.
- Add a comment header with the date and a note about auto-detection.
- If no owner was confirmed for any module, do NOT create `ownership.yaml`. Note in the report: "No owner assignments confirmed."

Check before creating/updating:

```bash
cat opendesign/ownership.yaml 2>/dev/null && echo "EXISTS" || echo "NEW"
```

If `EXISTS`: merge mode -- preserve entries for modules not scanned, update entries for confirmed modules.
If `NEW`: create with confirmed entries only.

---

## Step 9: Report Result

```
OpenDesign discover complete.

Project type: <type>
Confidence: <overall>

Created:
  opendesign/modules/<module-name>.md
  opendesign/modules/<module-name>.md

Updated:
  opendesign/index.yaml (modules section)

Owner assignments:
  Created/Updated: opendesign/ownership.yaml (<N> modules assigned)
  Or: "No owner assignments confirmed -- run /opendesign:discover again to detect owners."

Skipped (already existed):
  opendesign/modules/<module-name>.md

Uncertain modules (needs confirmation):
  ⚠ <module-name> -- <reason>

Next steps:
  1. Review each module file and fill in descriptions
  2. Assign REQ IDs by running /opendesign:prd
  3. Review module dependencies in opendesign/modules/<module-name>.md
  4. Review owner assignments in opendesign/ownership.yaml -- re-run /opendesign:discover to refresh
  5. Re-run /opendesign:discover after project structure changes
```

Also output the Chinese version of the next steps:

```
下一步建议：
  1. 检查每个 modules/*.md 文件并补充描述
  2. 运行 /opendesign:prd 生成完整 REQ 文件和 PRD
  3. 检查模块依赖关系
  4. 检查 opendesign/ownership.yaml 确认模块负责人
  5. 项目结构变化后可重新运行 /opendesign:discover
```

### Trellis Detection

Detect Trellis:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append:

```
  5. (Optional) Trellis detected:
     python3 ./.trellis/scripts/task.py create "<your task title>"
```

---

## Degradation Strategy Reference

These are the rules that ensure discover never fails silently:

| Scenario | Behavior |
|----------|----------|
| No `opendesign/` directory | Stop, tell user to run `/opendesign:init` first |
| Project has no recognizable structure | Output `⚠ Uncertain` for all candidates, ask user to confirm |
| No source directories found (empty project) | Output: "No source directories found. Create your first module manually or run `/opendesign:discover` again after adding code." |
| Flat project (all files in one directory) | Report: "Project has a flat structure with no clear module boundaries. Recommend a single `core` module or specify boundaries manually." |
| Mixed standard + uncertain modules | Output standard modules with `✓`, uncertain with `⚠`, let user confirm before writing |
| index.yaml missing or corrupted | Stop, tell user to run `/opendesign:init` to repair |
| All candidate modules already exist | Report: "All discovered modules already have files. Nothing to create." and skip file generation |
| No `requirements/` directory (no REQ files yet) | Continue without REQ file associations; note that `/opendesign:prd` should be run |
| `git log` returns no results (new project, no commits) | Note "No committers found" in owner candidates; skip owner detection for that module |
| `ownership.yaml` already exists with user-edited entries | Read existing entries; only suggest changes for modules where git log shows different primary committer. Never silently overwrite user-edited owner entries. |
| User declines all owner confirmations | Do not write/update `ownership.yaml`; note in report that no owners were assigned |

The key principle: **always produce a report with reasoning, never silently fail, always let the user confirm before writing. Discover does NOT generate REQ files -- it reads `related_files` from them for module associations. Owner detection is advisory -- never write to `ownership.yaml` without explicit user confirmation.**

---

## Later Context Rules

After discover completes, the project's AI context rules are:

1. Read `opendesign/index.yaml` first for the module topology.
2. Read `opendesign/modules/<module-name>.md` when working on a specific module.
3. Read `opendesign/requirements/REQ-NNN-<slug>.md` for full requirement text (canonical source).
4. Read `opendesign/prd.md` for product context and REQ overview.
5. Cross-module work should check dependent modules' files.
6. Module files are the bridge between high-level REQs (REQ files) and implementation details (code paths).
7. Read `opendesign/ownership.yaml` to identify module owners for questions and code review.
8. Cross-module work should notify the owners of affected modules listed in `ownership.yaml`.
