# /opendesign:impact

Analyze the impact scope of a requirement change or code change. Builds a dependency graph from `opendesign/index.yaml`, REQ file frontmatter (`depends_on`, `related_files`), and `opendesign/modules/*.md`, then traces which REQs, modules, and files are affected -- both directly (L1) and through cascading dependencies (L2-L5). Produces a structured impact report with risk levels. Read-only -- never modifies files.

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
3. Building the dependency graph from two sources:
   - `index.yaml` module `depends_on` entries (module-level)
   - REQ file frontmatter `depends_on` fields (REQ-level)
4. Reading `related_files` from REQ file frontmatter for precise code path impact analysis
5. Reading affected module files and REQ files for detail
6. Analyzing direct impacts (L1 -- immediately affected REQs, modules, code paths)
7. Analyzing cascading impacts (L2-L5 through dependency chains, up to 4+ hops out)
8. Assessing risk levels (Low/Medium/High) for each impact path, including REQ-level dependency chain depth
9. Identifying test impacts (new tests needed, existing tests to update)
10. Outputting a structured impact report with direct impacts, cascading impacts, risks, REQ-level dependency table, and suggested tasks
11. Providing next steps: prioritize high-risk items, create change records if needed, suggest Trellis tasks

## Key Behaviors

- **Read-only**: never modifies any file. Only produces an analysis report.
- **Dual dependency graph**: builds from both module-level (`index.yaml` depends_on) and REQ-level (REQ file frontmatter depends_on) dependencies.
- **REQ file frontmatter utilized**: reads `related_files` for precise code path analysis and `depends_on` for REQ-level cascade analysis.
- **Direct vs cascading (L1-L5)**: clearly distinguishes immediate impacts (L1) from impacts propagated through dependency chains (L2-L5).
- **Risk assessment**: assigns Low/Medium/High risk levels to each impact path with reasoning.
- **Auto-detects context**: if no change context is provided, uses the most recent change record in `opendesign/changes/`.
- **Test impact analysis**: identifies which tests need to be created or updated.
- **Suggested tasks**: outputs actionable task suggestions for Trellis or manual development.
- **Independent command**: can also be triggered automatically by `/opendesign:change` (use --skip-impact to prevent).
