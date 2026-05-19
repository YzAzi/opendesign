---
name: context
description: "Project-local fallback for OpenDesign context loading. Reads opendesign/index.yaml, opendesign/context/current.json, and must_read files before development when the plugin skill is unavailable."
---

# OpenDesign Context Loading Fallback

Load the minimal, scoped requirements context before starting development in a project that has an `opendesign/` directory. This project-local fallback mirrors the plugin's `opendesign-context` workflow.

The goal is to give AI exactly the context it needs — no more, no less. The `index.yaml` provides a lightweight topology overview, and `context/current.json` scopes the file list to only what is relevant for the current task. The `must_read` / `may_need` / `do_not_read_by_default` mechanism prevents context bloat.

---

## Step 1: Verify Prerequisites

Check that `opendesign/` has been initialized:

```bash
ls opendesign/index.yaml 2>/dev/null && echo "READY" || echo "MISSING"
```

**If MISSING**: Inform the user that OpenDesign has not been initialized. Suggest running `/opendesign:init` first, or load the fallback init workflow at `.claude/skills/opendesign/init/SKILL.md`. Stop here.

**If READY**: Proceed to Step 2.

---

## Step 2: Read the Lightweight Index

Read `opendesign/index.yaml` first. This file is lightweight — it contains only mappings and summaries, never full requirement text (that lives in `prd.md`).

From `index.yaml`, note:
- Which **modules** exist and who owns them
- Module **dependency relationships** (`depends_on`)
- Which **requirements** exist and their **statuses** and **priorities**
- Which REQ IDs belong to which modules

This gives you a topology overview without loading full requirement text. Use this to understand scope before reading the heavier `prd.md`.

---

## Step 3: Read the Context Manifest

Read `opendesign/context/current.json`:

```bash
cat opendesign/context/current.json
```

Extract these fields and understand their meaning:

| Field | Meaning |
|-------|---------|
| `owner` | Who the current context is scoped for |
| `active_change` | Currently active change record path (`null` in MVP) |
| `affected_requirements` | REQ IDs that are in scope for the current task |
| `affected_modules` | Modules affected by the current task |
| `must_read` | Files that **MUST** be loaded before starting work |
| `may_need` | Files to load **only if** cross-module impact is discovered |
| `do_not_read_by_default` | Files **explicitly excluded** — do not auto-load |
| `suggested_tasks` | Optional list of suggested development task names |

---

## Step 4: Load Only must_read Files

Read every file listed in `must_read`. These are the minimal set needed for the current task — typically `opendesign/prd.md` and `opendesign/index.yaml`.

**Core rule**: Only load files from `must_read`. Do NOT preload files from `may_need` or `do_not_read_by_default`.

Read each file:
```bash
cat <file-path-from-must_read>
```

When reading `prd.md`, pay attention to:
- The `### REQ-NNN` headings (authoritative requirement definitions)
- **Acceptance criteria** under each requirement (testable standards)
- **Priority** and **Status** fields
- **Out of scope** section (what not to build)
- **Open questions** (unresolved items)

---

## Step 5: Output Loaded Context Summary

Before writing any code, output a structured summary so the user can confirm the scope:

```
Loaded requirements context:

  Owner: <owner>
  Active change: <active_change or "none">

  In-scope requirements:
    - REQ-XXX: <title> (status: <status>, priority: <priority>, module: <module>)
    - REQ-YYY: <title> (status: <status>, priority: <priority>, module: <module>)

  In-scope modules:
    - <module-name> (owners: <owner-list>)
    - <module-name> (owners: <owner-list>)

  Key acceptance criteria:
    1. <criterion from prd.md>
    2. <criterion from prd.md>

  Loaded files:
    - opendesign/prd.md
    - opendesign/index.yaml

  Available but not loaded (may_need):
    - <file> — load only if cross-module impact is discovered
```

If `affected_requirements` or `affected_modules` is empty (initial state, no scoping yet), note that the context manifest has not been scoped yet and treat all requirements as potentially relevant. Suggest the user scope the manifest by updating `affected_requirements` and `affected_modules`.

---

## Step 6: Trellis Detection (if present)

Check if Trellis is available:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

**If TRELLIS_EXISTS**:

1. Check for an active Trellis task:
   ```bash
   python3 ./.trellis/scripts/task.py current --source
   ```
2. If an active task exists, note it in the context summary.
3. If no active task and `suggested_tasks` in `current.json` is non-empty, suggest:
   ```
   Trellis detected. Suggested task titles from context manifest:
     - <task-title-1>
     - <task-title-2>

   Create a task:
     python3 ./.trellis/scripts/task.py create "<task-title>"
   ```
4. If no active task and `suggested_tasks` is empty, do not fabricate task titles. Instead:
   ```
   Trellis detected. No suggested task titles in the context manifest.
   Create a task manually:
     python3 ./.trellis/scripts/task.py create "<your task title>"
   ```

**If NO_TRELLIS**: No Trellis output. Proceed to scope confirmation.

---

## Step 7: Confirm Scope Before Coding

Ask the user to confirm the scope before proceeding. Do NOT start coding until the user confirms.

Example confirmation prompt:
- "以上是本任务关注的需求和验收标准。请确认范围，我将开始开发。"
- "Above are the requirements and acceptance criteria in scope. Please confirm and I will begin development."

---

## Cross-Module Discovery (During Development)

During development, if the current change appears to affect a module listed in `may_need` or `do_not_read_by_default`:

1. **Pause and explain**: "This change appears to affect `<module-name>`. Reason: `<specific reason>`."
2. **For files in `may_need`**: Request permission to read the file. After user confirmation, load it.
3. **For files in `do_not_read_by_default`**: Inform the user but do NOT load them automatically. The user must explicitly approve loading these excluded files.

This mechanism prevents AI from loading every requirement file at once, which would cause context bloat and distraction.

---

## After Development: Context Update Check

After completing development work, check whether the context manifest needs updating:

1. **New requirements created?** Update `opendesign/prd.md` (add `### REQ-NNN` section) and `opendesign/index.yaml` (add to `requirements` list and update the relevant module's `requirements` field).
2. **Requirement status changed?** Update `opendesign/index.yaml` (`requirements[].status`). If `prd.md` tracks status inline, update that too.
3. **New modules created?** Add a new entry to `modules` in `opendesign/index.yaml`.
4. **Context scope changed?** Update `opendesign/context/current.json`:
   - Add/remove REQ IDs in `affected_requirements`
   - Add/remove module names in `affected_modules`
   - Adjust `must_read` if new files are always needed
   - Add cross-module files to `may_need` if appropriate

If `.trellis/` exists, check for an active task first:

```bash
python3 ./.trellis/scripts/task.py current --source
```

If an active task exists, suggest updating the Trellis task's context:

```
(Optional) Requirements changed -- consider updating your Trellis task:
  python3 ./.trellis/scripts/task.py add-context <task-dir> implement "<file>" "<reason>"
```

Do not nag if no task is active.

---

## Reference: Core Spec Context Rules

The full, platform-independent context selection rules:

1. **Read index first** — `opendesign/index.yaml` is always read before any other `opendesign/` file. It provides a lightweight topology overview.
2. **Then read context manifest** — `opendesign/context/current.json` scopes the file list for the current task/owner.
3. **Only load must_read** — the AI defaults to loading only files explicitly listed in `must_read`.
4. **Cross-module discovery** — if the AI discovers impact on a module in `may_need`, it explains the reason before loading. It never auto-loads `do_not_read_by_default`.
5. **Output context before coding** — the AI always outputs a summary of loaded requirements, modules, and acceptance criteria before writing code.
6. **Update after changes** — after completing development, the AI checks whether files in `opendesign/` need updating to reflect the new state.
