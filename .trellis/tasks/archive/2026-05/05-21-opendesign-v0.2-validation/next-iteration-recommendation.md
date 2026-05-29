# Next Iteration Recommendations — OpenDesign v0.2 Validation

Date: 2026-05-21

---

## Overview

The v0.2 release is in good shape. The recommendations below are non-blocking improvements for v0.3+.

---

## Priority: High

### 1. Fix review Command Trellis Detection Gap

- **Description**: Add `test -d .trellis` detection and conditional Trellis task suggestion to the review command's next steps, consistent with prd and discover.
- **Rationale**: Consistency across commands improves user experience. Users who discover issues via review should get the same Trellis task creation hint they get from prd/discover.
- **Files**: `.claude-plugin/skills/opendesign-review/SKILL.md`, `.claude/skills/opendesign/review/SKILL.md`, `.codex/agents/opendesign-review.toml`
- **Effort**: Low (add ~10 lines to 3 files, mirrored from prd pattern)

### 2. Add Trellis Detection to Advise Command (Optional)

- **Description**: Currently advise explicitly excludes Trellis detection (per task PRD). Consider adding a soft Trellis hint after advise, since the user may want to create a task for the recommended approach.
- **Rationale**: The PRD says advise delegates to change, but users who get a "Feasible" assessment may want to create a Trellis task immediately. A soft hint (not nagging) would reduce friction.
- **Effort**: Low (add ~8 lines to 3 files)

### 3. Add Formal Trellis Detection Points for prd/review/discover to Bridge Spec

- **Description**: The bridge spec (`.trellis/spec/guides/opendesign-trellis-bridge.md`) defines formal detection points A-D (init, context, change, impact). The task PRD also requires prd, review, and discover to have Trellis detection, but these are not documented in the bridge spec.
- **Rationale**: Keep the bridge spec as the authoritative reference for all Trellis detection points.
- **File**: `.trellis/spec/guides/opendesign-trellis-bridge.md`
- **Effort**: Low (add "Point E: After PRD generation," "Point F: After review," "Point G: After discover" section)

---

## Priority: Medium

### 4. Runtime Testing for Degradation Scenarios

- **Description**: Current validation is a static file audit. The degradation strategy tables define correct behaviors on paper, but none have been tested with actual file system states (e.g., run discover with no opendesign/ directory and verify the error message).
- **Rationale**: Catch discrepancies between the written degradation table and actual behavior. Some commands may have undocumented edge cases (e.g., opendesign/ directory exists but is empty, YAML parse errors in index.yaml, JSON parse errors in context/current.json).
- **Effort**: Medium (create test fixture projects, run each command in each degradation state, verify output)

### 5. Command Chain Integration Testing

- **Description**: Test the full workflow: init -> discover -> prd -> review -> advise -> change -> impact. Verify that each command's output is consumable by the next command in the chain.
- **Rationale**: The commands are designed to compose (discover provides modules for prd, prd provides REQs for review, change provides records for impact, etc.). Static audit confirms this on paper, but runtime testing would verify actual file compatibility (e.g., does prd correctly parse the index.yaml format written by discover?).
- **Effort**: Medium (create a test scenario, run the full chain, verify each step's output files)

### 6. Cross-Platform Runtime Behavior Consistency

- **Description**: Verify that the same command produces structurally identical output when run through Claude plugin vs Codex agent. The static audit confirms the workflow steps match, but runtime behavior may diverge due to platform-specific AI behavior.
- **Rationale**: The PRD requires "cross-platform behavior consistency." The step counts and degradation tables match on paper, but actual output format (report structure, Chinese/English text, error message wording) may vary between Claude and Codex.
- **Effort**: Medium (run each command on both platforms with identical input, compare output structure)

---

## Priority: Low

### 7. Line Count Floor for Command Stubs

- **Description**: Command stubs are intentionally lightweight routing files (~35-41 lines). Consider setting a formal lower bound (e.g., 20 lines) in the PRD rather than the 100-line minimum that applies to skills/agents.
- **Rationale**: Prevents future tasks from flagging intentionally short routing files as incomplete. The current `>100 lines` criterion was correctly interpreted as applying only to skills/agents during this audit, but documenting the distinction would help future validators.
- **File**: `.trellis/tasks/05-21-opendesign-v0.2-validation/prd.md` (or future PRD templates)
- **Effort**: Trivial (update one sentence in a task template)

### 8. Add "Section:line" References to Degradation Tables

- **Description**: Degradation tables currently reference scenarios abstractly (e.g., "No opendesign/ directory"). Consider adding explicit section/step references (e.g., "No opendesign/ directory -> Step 1, see `ls opendesign/index.yaml` check").
- **Rationale**: Makes the tables more useful for debugging and maintenance. A future validator could trace each degradation rule back to the exact code check that enforces it.
- **Effort**: Medium (touch 18 files -- 6 commands x 3 platforms -- adding ~30 characters per scenario row)

### 9. Standardize "下一步建议" Item Counts

- **Description**: Chinese next steps vary in item count: discover has 4 items, prd has 3, review has 4, advise has 4, change has 4, impact has 5. Consider standardizing to 3-5 items across all commands.
- **Rationale**: Already within an acceptable range. No functional impact. Purely cosmetic.
- **Effort**: Trivial (re-evaluate during next command design session)

### 10. Document the `opendesign/requirements/REQ-NNN.md` Directory

- **Description**: The `opendesign/requirements/` directory for atomic requirement files (REQ-NNN.md) is defined in the global PRD (`docs/opendesign-prd.md` Section 6) but is explicitly out of scope for v0.2. No v0.2 command creates or reads this directory.
- **Rationale**: The directory path is reserved in the spec. Documenting it as "reserved for future use" in the init or discover skills would prevent confusion.
- **Files**: `.claude-plugin/skills/opendesign-init/SKILL.md` (Step 1 or Step 3)
- **Effort**: Trivial (add one line to init skill)

---

## Summary

| Priority | Count | Items |
|----------|-------|-------|
| High | 3 | Fix review Trellis gap, add advise Trellis hint (optional), formalize bridge spec detection points |
| Medium | 3 | Runtime degradation testing, command chain integration testing, cross-platform runtime consistency |
| Low | 4 | Command stub line floor, degradation table section refs, standardize next steps counts, document reserved directory |
