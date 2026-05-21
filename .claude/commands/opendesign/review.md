# /opendesign:review

Review all existing requirement documents (`opendesign/requirements/REQ-NNN-<slug>.md`, `opendesign/prd.md`, `opendesign/modules/*.md`, `opendesign/index.yaml`) for quality, consistency, and completeness. Produces a structured issue report with severity levels (Error, Warning, Info). This is a read-only audit command that never modifies files.

---

## Step 1: Load the Review Workflow

Prefer the installed plugin skill:

- Load `opendesign-review` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/review/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Loading all documents: REQ files (`opendesign/requirements/`), `prd.md`, `index.yaml`, `modules/*.md`
3. Running consistency checks:
   - REQ ID consistency (REQ files vs prd.md overview table vs index.yaml vs modules/*.md)
   - REQ file frontmatter validity (required fields, valid status/priority, YAML integrity)
   - Module reference validity (no dangling module references)
   - Status/priority values within valid ranges
   - Cross-file reference integrity (depends_on references, module file REQ references)
   - PRD structural checks (detect old embedded-REQ format as Warning)
4. Outputting a structured issue report with Error, Warning, and Info severity levels
5. Providing next steps: fix issues, re-run review, then run `/opendesign:advise`

## Key Behaviors

- **Read-only**: never modifies any file. Only produces a report.
- **Structured output**: every issue has severity, location, description, and fix suggestion.
- **Checks all documents that exist**: skips checks for missing files rather than failing.
- **REQ file frontmatter checks**: validates YAML frontmatter completeness and correctness.
- **Detects old format**: flags old-style `### REQ-NNN` chapters in prd.md and suggests `/opendesign:migrate`.
- **Explicit success case**: reports "All checks passed" when no issues found instead of silent success.
- **review vs advise boundary**: review examines existing document quality; advise evaluates new idea feasibility.
