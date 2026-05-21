# /opendesign:advise

Evaluate a proposed requirement change idea for feasibility and impact. Reads existing requirement documents (`opendesign/requirements/REQ-NNN-<slug>.md`, `opendesign/prd.md`, `opendesign/modules/*.md`, `opendesign/index.yaml`) to assess the idea and produces a structured assessment report with Feasibility, Impact Scope, Recommended Approach, Alternatives, and Risks. This is a read-only assessment command that never modifies files.

---

## Step 1: Load the Advise Workflow

Prefer the installed plugin skill:

- Load `opendesign-advise` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/advise/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Restating the user's change idea for confirmation
3. Loading existing context: REQ files (`opendesign/requirements/`), `prd.md`, `index.yaml`, `modules/*.md`
4. Analyzing the change:
   - Identifying affected REQs (with source REQ file paths), modules, and files
   - Assessing feasibility (consistency, conflicts, scope fit, constraints)
   - Mapping full impact scope (direct, cascading, test, documentation impacts)
   - Presenting alternatives if applicable
   - Listing risks and open questions
5. Outputting a structured assessment report
6. Providing next steps: if proceeding, run `/opendesign:change` (which will auto-run impact analysis)

## Key Behaviors

- **Read-only**: never modifies any file. Only produces an assessment report.
- **Confirmation first**: restates the user's idea before analyzing to ensure correct understanding.
- **Feasibility with reasoning**: always explains why a change is or is not feasible.
- **Concrete impact mapping**: identifies specific REQs (with REQ file paths), modules, and code paths affected.
- **Alternatives when helpful**: suggests alternative approaches when the proposed idea has drawbacks.
- **review vs advise boundary**: review examines existing document quality; advise evaluates new idea feasibility. review = document audit, advise = idea assessment.
- **Reads REQ files**: consults `opendesign/requirements/REQ-NNN-<slug>.md` for canonical requirement details.
