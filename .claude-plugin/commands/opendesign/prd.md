# /opendesign:prd

Generate or update REQ files (`opendesign/requirements/REQ-NNN-<slug>.md`) as canonical requirement sources and `opendesign/prd.md` as a summary view. Reads existing requirements, module definitions from `/opendesign:discover` outputs, and the requirements index. Detects old embedded REQ chapters and prompts migration.

---

## Step 1: Load the PRD Workflow

Prefer the installed plugin skill:

- Load `opendesign-prd` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/prd/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Detecting old-style prd.md with embedded REQ chapters (prompting migration if found)
2. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
3. Reading existing state: REQ files (`opendesign/requirements/`), `prd.md`, `index.yaml`, `modules/*.md`, `context/current.json`
4. Detecting the document language (Chinese-first if existing PRD is Chinese)
5. Assembling REQ data from existing REQ files, index.yaml, and module files
6. Presenting a draft preview of REQ files to create/update and asking user to confirm
7. Writing REQ files to `opendesign/requirements/REQ-NNN-<slug>.md` (YAML frontmatter + Markdown body)
8. Writing `opendesign/prd.md` as summary view (REQ overview table, no embedded REQ text)
9. Updating `opendesign/index.yaml` to sync requirements from REQ file frontmatter
10. Updating `opendesign/context/current.json` (if exists) with affected requirements and REQ file paths
11. Outputting next steps: `/opendesign:review` to validate, and Trellis task suggestion (if applicable)

## Key Behaviors

- **Read before write**: always loads existing state to avoid losing user edits.
- **REQ files are canonical**: `opendesign/requirements/REQ-NNN-<slug>.md` is the authoritative source for each requirement.
- **prd.md is summary view**: product context + REQ overview table. Never embeds full REQ text.
- **Migration detection**: detects old `### REQ-NNN` chapters in prd.md and prompts `/opendesign:migrate`.
- **Preserve existing REQs**: never deletes or renumbers existing REQ IDs without user confirmation.
- **Integrate modules**: pulls module information from `index.yaml` and `modules/*.md`.
- **Language-aware**: follows Chinese-first if existing documents are in Chinese.
- **Confirmation before finalizing**: presents a draft preview and waits for user approval.
- **Never dual-write**: full REQ content only lives in REQ files.
- **Slug from title**: file slugs derived from REQ title using kebab-case.
