# /opendesign:change

Process a requirement change by creating a change record (`opendesign/changes/<date>-<slug>.md`), updating affected REQ sections in `opendesign/prd.md` and `opendesign/modules/*.md`, and syncing `opendesign/index.yaml`. This is a write operation that modifies files only after user confirmation.

---

## Step 1: Load the Change Workflow

Prefer the installed plugin skill:

- Load `opendesign-change` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/change/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Reading existing state: `prd.md`, `index.yaml`, `modules/*.md`, `changes/`
3. Understanding the user's change description and restating it for confirmation
4. Identifying affected REQs (new, modified, deprecated) and modules
5. Presenting a change plan preview and asking the user to confirm before writing
6. Creating the change record in `opendesign/changes/<YYYY-MM-DD>-<slug>.md`
7. Updating affected REQ sections in `opendesign/prd.md`
8. Updating affected module files in `opendesign/modules/*.md`
9. Updating `opendesign/index.yaml` (REQ statuses, module entries, `updated` field)
10. Updating `opendesign/context/current.json` (if exists) with the new change context
11. Outputting next steps: run `/opendesign:impact` to analyze impact scope

## Key Behaviors

- **Read before write**: always loads existing state to avoid losing user edits.
- **Confirmation before writing**: presents a complete change plan and waits for user approval.
- **Creates change record**: generates a structured change record in `opendesign/changes/` for audit trail.
- **Updates REQ text**: modifies `prd.md` REQ sections and module files in sync with the change.
- **Preserves deprecated REQs**: marks REQs as `Deprecated` rather than deleting them, preserving traceability.
- **Creates changes/ directory**: auto-creates `opendesign/changes/` if it does not yet exist.
- **Language-aware**: follows Chinese-first if existing documents are in Chinese.
