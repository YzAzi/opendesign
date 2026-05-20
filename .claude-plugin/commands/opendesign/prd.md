# /opendesign:prd

Generate or update a comprehensive PRD document (`opendesign/prd.md`). Reads existing requirements, module definitions from `/opendesign:discover` outputs, and the requirements index, then produces a structured PRD with Goal, Requirements (REQ-NNN), Modules overview, and Acceptance Criteria.

---

## Step 1: Load the PRD Workflow

Prefer the installed plugin skill:

- Load `opendesign-prd` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/prd/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Reading existing state: `prd.md`, `index.yaml`, `modules/*.md`, `context/current.json`
3. Detecting the document language (Chinese-first if existing PRD is Chinese)
4. Assembling the PRD with: Goal, Requirements (REQ-NNN), Modules Overview, Acceptance Criteria, Out of Scope, Risks
5. Presenting a draft preview and asking the user to confirm before writing
6. Writing `opendesign/prd.md`
7. Updating `opendesign/index.yaml` to sync requirements
8. Updating `opendesign/context/current.json` (if exists) with affected requirements
9. Outputting next steps: `/opendesign:review` to validate, and Trellis task suggestion (if applicable)

## Key Behaviors

- **Read before write**: always loads existing state to avoid losing user edits.
- **Preserve existing REQs**: never deletes or renumbers existing REQ IDs without user confirmation.
- **Integrate modules**: pulls module information from `index.yaml` and `modules/*.md` into the PRD.
- **Language-aware**: follows Chinese-first if existing documents are in Chinese.
- **Confirmation before finalizing**: presents a draft preview and waits for user approval.
- **Read-only analysis before write**: the analysis steps are non-destructive; only Step 6 writes files.
