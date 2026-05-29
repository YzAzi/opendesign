# Bug List — OpenDesign v0.2 Validation

Date: 2026-05-21

---

## Summary

| # | Severity | Command | Description |
|---|----------|---------|-------------|
| 1 | Minor | review | Missing Trellis detection in review command (all 3 platforms) |

**Total bugs found: 1** (0 Critical, 0 Major, 1 Minor)

---

## Bug 1: review Command Missing Trellis Detection

### Metadata

- **Severity**: Minor
- **Command affected**: `/opendesign:review`
- **Files affected** (3):
  - `.claude-plugin/skills/opendesign-review/SKILL.md`
  - `.claude/skills/opendesign/review/SKILL.md`
  - `.codex/agents/opendesign-review.toml`
- **Dimension**: F (Trellis Detection)

### Description

The review command does not include a Trellis detection block (`test -d .trellis`) in its next steps output. The task PRD explicitly requires prd, review, and discover to have Trellis detection. The other two commands (prd and discover) both have Trellis detection, but review was overlooked.

### What Happens

After running `/opendesign:review` and receiving the review report, the user does not get an optional Trellis task suggestion. This is inconsistent with prd and discover, which both append a Trellis task creation hint to their next steps.

### Evidence

- **Plugin review** (`.claude-plugin/skills/opendesign-review/SKILL.md`): Step 5 (Output Next Steps, lines 244-251) lists 4 next step items. No `test -d .trellis` check. No Trellis suggestion.
- **Fallback review** (`.claude/skills/opendesign/review/SKILL.md`): Same structure. No Trellis detection.
- **Codex review** (`.codex/agents/opendesign-review.toml`): Same structure. No Trellis detection.

Compare with **prd** command (which has it):

- Plugin prd Step 9 (lines 297-310): Has `### Trellis Detection` section with `test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"` and a conditional task creation suggestion.

### Repro Steps

1. Open a project that has both `opendesign/` and `.trellis/` directories.
2. Run `/opendesign:review`.
3. Observe the report output and next steps section.
4. Notice no Trellis task suggestion appears in the next steps, whereas `/opendesign:prd` and `/opendesign:discover` both include one.

### Impact

- **User experience**: Minor inconsistency. Users who run review and then want to create a Trellis task for fixing issues must do so manually without a contextual prompt.
- **Functional**: None. The review command still produces its core output (issue report) correctly.
- **Bridge spec compliance**: The bridge spec does not define a formal detection point for review, so this is not a bridge spec violation. It is a consistency gap relative to prd and discover.

### Suggested Fix

Add a Trellis Detection section to all three review platforms, mirroring the pattern used in prd:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

If `TRELLIS_EXISTS`, append to the next steps:

```
  5. (Optional) Trellis detected. Address review findings with a task:
     python3 ./.trellis/scripts/task.py create "Fix review issues in <module>"
```
