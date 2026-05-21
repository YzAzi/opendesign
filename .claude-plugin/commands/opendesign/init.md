# /opendesign:init

Initialize the OpenDesign requirements directory in the current project. This command creates `opendesign/requirements/REQ-001-<slug>.md` (canonical REQ source), `opendesign/prd.md` (summary view), `opendesign/index.yaml`, and `opendesign/context/current.json` using the OpenDesign Core Spec templates.

---

## Step 1: Load the Init Workflow

Prefer the installed plugin skill:

- Load `opendesign-init` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/init/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Checking if `opendesign/` already exists
2. Detecting project context (name, owner, Trellis presence)
3. Creating the directory structure including `opendesign/requirements/`
4. Creating `opendesign/requirements/REQ-001-<slug>.md` as the canonical REQ file (YAML frontmatter + Markdown body)
5. Creating `opendesign/prd.md` as a summary view (REQ overview table, not embedded REQ chapters)
6. Creating `opendesign/index.yaml` as a lightweight index
7. Creating `opendesign/context/current.json` as the AI context manifest (with REQ files in must_read)
8. Outputting a summary, next steps, and a no-overwrite reminder for reruns
9. Pointing follow-up development to `opendesign-context` or `.claude/skills/opendesign/context/SKILL.md`
