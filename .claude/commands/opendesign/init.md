# /opendesign:init

Initialize the OpenDesign requirements directory in the current project. This command creates `opendesign/prd.md`, `opendesign/index.yaml`, and `opendesign/context/current.json` using the OpenDesign Core Spec templates.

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
3. Creating the directory structure
4. Creating `opendesign/prd.md` from the Core Spec template
5. Creating `opendesign/index.yaml` as a lightweight index
6. Creating `opendesign/context/current.json` as the AI context manifest
7. Outputting a summary, next steps, and a no-overwrite reminder for reruns
8. Pointing follow-up development to `opendesign-context` or `.claude/skills/opendesign/context/SKILL.md`
