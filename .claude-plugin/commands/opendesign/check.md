# /opendesign:check

Check requirement-code drift by analyzing acceptance criteria (AC) coverage. Reads all non-Deprecated REQ files from `opendesign/requirements/`, extracts each AC and its `related_files` code paths, then scans the referenced code to assess whether each AC is implemented. Outputs a per-REQ+AC coverage report with covered/partial/missing/needs-confirmation status, evidence, missing items, and suggested follow-up actions. Read-only -- never modifies files.

---

## Step 1: Load the Check Workflow

Prefer the installed plugin skill:

- Load `opendesign-check` when the OpenDesign plugin is installed.

If the plugin skill is unavailable and this repository is being used as the fallback integration:

- Load `.claude/skills/opendesign/check/SKILL.md` and follow it step by step.

Do not mix plugin and fallback skills in the same run.

The workflow will guide you through:
1. Verifying `opendesign/` is initialized (via `opendesign/index.yaml`)
2. Determining the check scope (user-specified REQ, module, path, or all non-Deprecated REQs)
3. Reading all in-scope REQ files: extracting ACs and `related_files` from YAML frontmatter
4. Scanning referenced code paths for implementation evidence of each AC
5. Classifying each AC as: covered (code clearly implements it), partial (incomplete), missing (no code found), or needs-confirmation (ambiguous)
6. Assembling a structured report with summary statistics, per-REQ AC tables, and per-module summaries
7. Outputting next steps: prioritize missing ACs, review partial ACs, resolve needs-confirmation items, suggest Trellis tasks for gaps

## Key Behaviors

- **Read-only**: never modifies any file. Only produces a coverage analysis report.
- **Scope control**: supports limiting to a specific REQ (`REQ-003`), module (`auth`), or code path (`src/auth/`). Defaults to all non-Deprecated REQs.
- **AC-level granularity**: each individual acceptance criterion is checked independently against the code.
- **Four statuses**: covered (clear code match), partial (code exists but incomplete), missing (no code found), needs-confirmation (ambiguous -- human judgment needed).
- **Evidence-driven**: every status includes specific evidence -- file paths, function names, or search descriptions.
- **Concrete follow-ups**: every non-covered AC gets a specific suggested action.
- **No testing, no fixing**: does not run tests, does not propose code changes, does not check REQ status consistency. Pure coverage analysis.
- **Graceful degradation**: handles missing files, empty related_files, large codebases, and binary files gracefully (see degradation table in the skill).
