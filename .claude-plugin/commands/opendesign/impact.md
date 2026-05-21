# /opendesign:impact

Analyze the impact scope of a requirement change or code change. Builds a dependency graph from `opendesign/index.yaml` and `opendesign/modules/*.md`, then traces which REQs, modules, and files are affected -- both directly (L1) and through cascading dependencies (L2-L5). Produces a structured impact report with risk levels. Read-only -- never modifies files.

---

## Step 1: Load the Impact Workflow

Prefer the installed plugin skill:

- Load `opendesign-impact` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/impact/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Determining the change context (user-provided, most recent change record, or asking for input)
3. Building the dependency graph from `index.yaml` module `depends_on` entries
4. Reading affected module files and `prd.md` (if exists) for detail
5. Analyzing direct impacts (L1 -- immediately affected REQs, modules, code paths)
6. Analyzing cascading impacts (L2-L5 through dependency chains, up to 4+ hops out)
7. Assessing risk levels (Low/Medium/High) for each impact path
8. Identifying test impacts (new tests needed, existing tests to update)
9. Outputting a structured impact report with direct impacts, cascading impacts, risks, and suggested tasks
10. Providing next steps: prioritize high-risk items, create change records if needed, suggest Trellis tasks

## Key Behaviors

- **Read-only**: never modifies any file. Only produces an analysis report.
- **Dependency graph analysis**: builds a directed graph from `index.yaml` module dependencies and traverses it for cascading impacts.
- **Direct vs cascading (L1-L5)**: clearly distinguishes immediate impacts (L1) from impacts propagated through dependency chains (L2-L5).
- **Risk assessment**: assigns Low/Medium/High risk levels to each impact path with reasoning.
- **Auto-detects context**: if no change context is provided, uses the most recent change record in `opendesign/changes/`.
- **Test impact analysis**: identifies which tests need to be created or updated.
- **Suggested tasks**: outputs actionable task suggestions for Trellis or manual development.
