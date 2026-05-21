# /opendesign:discover

Scan the project file tree to identify module boundaries and generate `opendesign/modules/<module-name>.md` for each discovered module. Reads `related_files` from REQ file frontmatter to build module-code path associations. Updates `opendesign/index.yaml` with the module topology.

---

## Step 1: Load the Discover Workflow

Prefer the installed plugin skill:

- Load `opendesign-discover` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/discover/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Reading REQ files from `opendesign/requirements/` to extract `related_files` for module association
3. Scanning the project structure (descriptors, source roots, monorepo signals)
4. Classifying candidate modules with confidence levels
5. Assigning REQ IDs using REQ file frontmatter (`module` and `related_files` fields)
6. Outputting a best-guess analysis with `⚠ Uncertain` markers for low-confidence modules
7. Asking the user to confirm before writing any files
8. Generating `opendesign/modules/<module-name>.md` for each confirmed module
9. Updating `opendesign/index.yaml` modules section
10. Outputting a summary, next steps (`/opendesign:prd`), and Trellis task suggestion (if applicable)

## Key Behaviors

- **No silent failures**: always outputs a report with reasoning, even for non-standard projects.
- **No overwrite without approval**: existing module files are never modified unless the user explicitly agrees.
- **Uncertainty is explicit**: low-confidence modules are marked `⚠ Uncertain` with the reason.
- **Does NOT generate REQ files**: REQ files are managed by `/opendesign:prd` and `/opendesign:change`.
- **Reads REQ file related_files**: uses `related_files` from REQ frontmatter to help build module-code path associations.
- **Confirmation before writing**: the analysis is always shown to the user before any files are created.
