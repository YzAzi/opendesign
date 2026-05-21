# /opendesign:migrate

Extract embedded `### REQ-NNN` chapters from old-style `opendesign/prd.md` into independent `opendesign/requirements/REQ-NNN-<slug>.md` files with YAML frontmatter + Markdown body. Rewrites `prd.md` as a summary view. Requires user confirmation before writing.

---

## Step 1: Load the Migrate Workflow

Prefer the installed plugin skill:

- Load `opendesign-migrate` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/migrate/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized
2. Detecting old-style `### REQ-NNN` chapters in `prd.md`
3. Extracting REQ metadata (status, priority, module, description, acceptance criteria)
4. Deriving file slugs from REQ titles using kebab-case
5. Presenting a migration plan and waiting for user confirmation
6. Creating `opendesign/requirements/REQ-NNN-<slug>.md` files with YAML frontmatter
7. Backing up `prd.md` as `prd.md.bak`
8. Rewriting `prd.md` as a summary view (REQ overview table, no embedded REQ text)
9. Updating `index.yaml` requirements section
10. Updating `context/current.json` must_read paths

## Key Behaviors

- **Never migrate without user confirmation**: presents plan and waits for explicit approval.
- **Never overwrite existing REQ files** without user approval.
- **Preserves REQ IDs exactly** as they appear in the old prd.md.
- **Backs up original prd.md** to `prd.md.bak` before rewriting.
- **Defaults missing fields**: status=Draft, priority=P3, module=core, depends_on=[], related_files=[].
- **Idempotent**: detecting no `### REQ-NNN` headings reports "Nothing to migrate" and stops.
- **Extract only, never lose**: all metadata and content from old prd.md is preserved in REQ files.
- **REQ files become canonical**, prd.md becomes summary view.
