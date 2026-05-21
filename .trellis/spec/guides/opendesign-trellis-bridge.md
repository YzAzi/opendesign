# OpenDesign / Trellis Bridge

> Integration conventions when both `opendesign/` and `.trellis/` are present in a project.

---

## Overview

OpenDesign and Trellis serve different layers of the development workflow:

- **OpenDesign** (`opendesign/`) provides stable, persistent requirements context -- the "what" and "why" that outlasts any single coding session.
- **Trellis** (`.trellis/`) manages task lifecycle, spec injection, and quality gates -- the "how" and "when" of implementation.

When both systems coexist in a project, this document defines how they interact. When only OpenDesign exists (no `.trellis/`), all OpenDesign behaviors remain unchanged -- there are zero Trellis hints or side-effects.

This document defines **conventions**, not automation. AI follows them voluntarily. OpenDesign never directly modifies `.trellis/` internal files.

---

## 1. Detection Logic

### 1.1 Detection Points

AI detects `.trellis/` at three points in the OpenDesign workflow. These detection points are already implemented in the `opendesign-init` and `opendesign-context` skills/agents.

**Point A: After `/opendesign:init` completes** (implemented in `opendesign-init`)

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append to the init completion report:

```
  5. (Optional) Trellis detected:
     python3 ./.trellis/scripts/task.py create "<your task title>"
```

If `NO_TRELLIS`, no Trellis line appears in the output.

**Point B: Before development starts** (open during context loading)

When `opendesign-context` completes its scope confirmation (Step 6), if `.trellis/` exists:

- Check `python3 ./.trellis/scripts/task.py current --source` for an active task.
- If an active task exists, note it in the context summary.
- If no active task, suggest creating one if the scope includes concrete implementation work.

**Point C: After requirements change** (triggered by `/opendesign:change`)

After `/opendesign:change` writes a change record and updates `opendesign/` files (new REQ, status change, module change), if `.trellis/` exists:

- Suggest the user may need to update their active Trellis task's context.
- Remind them that `task.py add-context` can register new spec/research files in `implement.jsonl`.

**Point D: After impact analysis** (triggered by `/opendesign:impact`)

After `/opendesign:impact` produces an impact report, if `.trellis/` exists:

- Suggest Trellis task titles for each affected module or REQ in the impact report.
- If an active Trellis task exists and overlaps with an affected module, suggest `task.py add-context` to update the task's context.

### 1.2 When Only OpenDesign Exists

When `.trellis/` is absent, no Trellis-related output appears at any point. Detection still runs (it is a zero-cost filesystem check) but the result is silently discarded. All core OpenDesign behavior -- init, context loading, scope confirmation, post-development updates -- proceeds identically whether `.trellis/` exists or not.

---

## 2. Context Manifest to implement.jsonl Mapping

When creating or curating a Trellis task that references OpenDesign requirements, the `context/current.json` manifest can inform `implement.jsonl` entries. The mapping is voluntary and advisory -- the task author makes the final decision.

### 2.1 Mapping Table

```
context/current.json field      implement.jsonl action
─────────────────────────────────────────────────────
must_read[]                     Add as {file, reason} entries
  EXCEPT: opendesign/index.yaml   Do NOT add (it is the topology source, not a spec)
may_need[]                      Do NOT add automatically (the task author decides)
do_not_read_by_default[]        Do NOT add (explicitly excluded from context)
affected_requirements[]         Reference in the Trellis task's prd.md (see section 4)
suggested_tasks[]               Suggest as Trellis task titles when creating new tasks
```

### 2.2 Rationale

- **`must_read` becomes `implement.jsonl`**: These are the files the AI must read before coding. For a Trellis task, the implement sub-agent needs the same files injected via `implement.jsonl`. The exception is `opendesign/index.yaml` -- it is a topology index (analogous to `.trellis/spec/` index files), not a spec or research document the sub-agent needs to consult.

- **`may_need` stays out**: These files are for cross-module impact discovery, not pre-loaded context. The Trellis task author can add them to `implement.jsonl` manually if they know the task spans modules.

- **`do_not_read_by_default` stays out**: Explicitly excluded from AI context. Adding them to `implement.jsonl` would defeat their purpose.

### 2.3 Example

Given `context/current.json`:

```json
{
  "must_read": [
    "opendesign/prd.md",
    "opendesign/index.yaml",
    "docs/architecture.md",
    "specs/api-contract.yaml"
  ],
  "may_need": [
    "opendesign/modules/billing.md"
  ],
  "do_not_read_by_default": [
    "opendesign/modules/legacy-dashboard.md"
  ],
  "affected_requirements": ["REQ-001", "REQ-004"],
  "suggested_tasks": ["update-auth-login-flow", "update-auth-tests"]
}
```

The corresponding `implement.jsonl` (after excluding `index.yaml`):

```jsonl
{"file": "opendesign/prd.md", "reason": "Requirements context -- REQ-001, REQ-004"}
{"file": "docs/architecture.md", "reason": "Architecture overview referenced by must_read"}
{"file": "specs/api-contract.yaml", "reason": "API contract referenced by must_read"}
```

`may_need` and `do_not_read_by_default` entries are not added. `suggested_tasks` become candidate Trellis task titles (see Section 3).

### 2.4 Discovery Command

To discover the current mapping from an active Trellis task:

```bash
# Check if opendesign context exists
cat opendesign/context/current.json 2>/dev/null

# Compare against current implement.jsonl
python3 ./.trellis/scripts/task.py list-context <task-dir> implement
```

---

## 3. Task Creation Hints

When Trellis is detected during the OpenDesign workflow, AI provides contextual prompts. These prompts are advisory -- the user decides whether to act on them.

### 3.1 After init

When `opendesign-init` completes and `.trellis/` exists:

```
(Optional) Trellis detected:
  python3 ./.trellis/scripts/task.py create "<your task title>"
```

Choose a title that reflects the primary requirement, such as the project name or the first REQ summary. The `--slug` flag is optional; if omitted, `task.py create` derives it from the title.

### 3.2 After context loading

When `opendesign-context` outputs its loaded context summary and `.trellis/` exists:

```
Active requirements: REQ-001, REQ-004

Trellis detected. Suggested task titles from context manifest:
  - "update-auth-login-flow"
  - "update-auth-tests"

Create a task:
  python3 ./.trellis/scripts/task.py create "update-auth-login-flow"

If a task is already active:
  python3 ./.trellis/scripts/task.py current --source
```

If `suggested_tasks` is empty, do not fabricate task titles. Instead:

```
Trellis detected. No suggested task titles in the context manifest.
Create a task manually:
  python3 ./.trellis/scripts/task.py create "<your task title>"
```

### 3.3 After requirements change (from `/opendesign:change`)

When `/opendesign:change` completes and `.trellis/` exists:

```
(Optional) Requirements changed -- consider creating a Trellis task:
  python3 ./.trellis/scripts/task.py create "<task title>"

If a task is already active, update its context:
  python3 ./.trellis/scripts/task.py add-context <task-dir> implement "<file>" "<reason>"
```

Only suggest updating context if the user has an active Trellis task. Do not nag about Trellis if no task is active.

### 3.4 After impact analysis (from `/opendesign:impact`)

When `/opendesign:impact` completes its impact report and `.trellis/` exists, append suggested Trellis task titles derived from the affected modules or REQs. Each affected module with High risk should generate a specific task suggestion:

```
Trellis detected. Suggested tasks from impact analysis:
  - "Mitigate REQ-003 impact on auth module"
  - "Update billing module for REQ-005 change"

Create a task:
  python3 ./.trellis/scripts/task.py create "<task title>"
```

If no High or Medium risk impacts are found, do not fabricate task titles.

---

## 4. REQ ID Reference Convention

### 4.1 Format

Trellis task `prd.md` may reference OpenDesign REQ IDs using the same format: `REQ-NNN` (three-digit, zero-padded). The ID must exactly match the `id` field in `opendesign/index.yaml` and the `# REQ-NNN` heading in the canonical REQ file (`opendesign/requirements/REQ-NNN-<slug>.md`).

### 4.2 Placement

Reference REQ IDs in the Trellis task prd.md's requirements section:

```markdown
## Requirements

This task implements the following OpenDesign requirements:

- **REQ-001**: User login flow -- see `opendesign/requirements/REQ-001-<slug>.md` for full acceptance criteria
- **REQ-004**: Session token refresh -- see `opendesign/requirements/REQ-004-<slug>.md` for full acceptance criteria
```

The Trellis prd.md includes the REQ ID and a short title or summary for readability, but does not duplicate the full requirement text. The authoritative definition remains in the REQ file (`opendesign/requirements/REQ-NNN-<slug>.md`). The Trellis prd.md focuses on implementation specifics (code paths, technical decisions, sequencing) rather than reproducing requirements.

### 4.3 Traceability Chain

REQ IDs create a traceability chain across the two systems:

```
OpenDesign REQ ID (REQ file: opendesign/requirements/REQ-NNN-<slug>.md)
  → OpenDesign index.yaml (requirement -> module -> owner)
  → Trellis task prd.md (REQ reference -> implementation detail)
  → Code paths (commits reference task, task references REQ)
  → Test paths (tests validate acceptance criteria from REQ file)
```

This is a convention, not enforced by automation. The traceability is readable by both humans and AI scanning the repository.

### 4.4 Example

In `opendesign/index.yaml`:

```yaml
requirements:
  - id: REQ-001
    title: "User login with email and password"
    module: auth
    status: Draft
    priority: P0
```

In `.trellis/tasks/05-19-auth-login/prd.md`:

```markdown
## Requirements

- **REQ-001**: User login with email and password (P0, module: auth)
  See `opendesign/requirements/REQ-001-user-login.md` for acceptance criteria.
```

---

## Constraints

1. **OpenDesign never directly modifies `.trellis/` internal files.** Trellis task creation, context management, and task lifecycle are handled by `task.py` and the user. OpenDesign only detects Trellis presence and suggests actions.

2. **When `.trellis/` is absent, all OpenDesign behaviors remain unchanged.** The detection check still runs (it is a zero-cost `test -d`), but no Trellis output appears. The core init and context-loading workflows are identical with or without Trellis.

3. **This document defines conventions; AI follows them voluntarily.** There is no enforcement mechanism. The conventions are written into the OpenDesign skills/agents (`.claude-plugin/skills/`, `.codex/agents/`) as conditional steps -- the AI follows them because the skill/agent instructions say to, not because a bridge mechanism forces it.

4. **The mapping in Section 2 is advisory.** The Trellis task author decides which files go into `implement.jsonl`. The mapping from `context/current.json` is a starting point, not a rule.
