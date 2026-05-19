# Next Iteration Recommendations (v0.2.0)

**Date**: 2026-05-19
**Task**: 05-19-04-opendesign-mvp-validation

---

## Priority 1: Fix Known P1 Bugs (v0.1.1)

These should be addressed as a patch before new features.

### 1.1 Implement Trellis Point B in context skills

**Effort**: Small (add ~15 lines to each context skill/agent)

Add Trellis detection and active-task checking to the context loading flow (after scope confirmation in Step 5/6):

```
If `.trellis/` exists:
  - Run `test -d .trellis && python3 ./.trellis/scripts/task.py current --source`
  - If an active task exists, note it in the context summary.
  - If no active task and context manifest has `suggested_tasks`, output the task suggestion template.
```

### 1.2 Complete Trellis Point C in context skills

**Effort**: Small (change ~3 lines in each context skill/agent)

Replace the vague "suggest that the user may want to update their Trellis task's context" with the full bridge convention output from Section 3.3.

---

## Priority 2: New Features (v0.2.0)

### 2.1 /opendesign:discover command

**Effort**: Medium

Auto-discover project structure and requirements. AI reads source tree, identifies modules, generates initial REQs. This was identified as a clear next step in the product discovery spec.

### 2.2 modules/ directory support

**Effort**: Medium

Add `opendesign/modules/<module-name>.md` support for per-module requirement files. Currently only `prd.md` holds all requirements. Module-level files enable better scoping for large projects.

### 2.3 /opendesign:change command

**Effort**: Medium

Record requirement changes in `opendesign/changes/`. Each change record links to affected REQ IDs and modules. Enables traceable requirement evolution.

### 2.4 /opendesign:impact command

**Effort**: Medium

Given a code change, use index.yaml's module dependency graph to identify potentially affected requirements and modules. Helps with regression analysis.

---

## Priority 3: Quality Improvements

### 3.1 Align prd.md template with Core Spec or document the choice

**Effort**: Small (decision + docs)

Resolve BUG-003: either localize templates to Chinese (matching Core Spec), keep English (and document the localization choice), or provide both. The three implementations should remain mutually consistent regardless of choice.

### 3.2 Add valid value hints to template fields

**Effort**: Trivial (few lines per template)

Resolve BUG-004: add valid value ranges to template status/priority fields as comments or inline hints:
```
**Status**: Draft | Confirmed | In-Progress | Done
**Priority**: P0 | P1 | P2 | P3
```

### 3.3 Add dry-run test suite

**Effort**: Medium

Create a scripted test that:
1. Creates temp directory
2. Simulates init (create 3 files)
3. Validates file schemas
4. Tests no-overwrite
5. Tests partial-missing repair
6. Simulates context loading flow
7. Tests hook script in both modes

This would allow regression testing after every change.

### 3.4 Remove duplicated templates from fallback skills

**Effort**: Small

Currently, both plugin skills and fallback skills contain full copies of the same templates. Consider having fallback skills reference or symlink the plugin skills to reduce maintenance burden. If full duplication is intentional (for standalone installs), document the policy.

---

## Priority 4: Platform Expansion (v0.3.0+)

### 4.1 Gemini adapter

**Effort**: Medium

Create `.gemini/` equivalents of the Codex adapter. Gemini uses a skills system that maps well to OpenDesign's skill/agent pattern.

### 4.2 Cursor rules adapter

**Effort**: Small

Add OpenDesign detection and guidance to `.cursorrules` / `.cursor/rules/` for Cursor users.

### 4.3 Copilot instructions

**Effort**: Small

Add OpenDesign instructions to `.github/copilot-instructions.md` for GitHub Copilot users.

---

## Priority 5: Trellis Enhance

### 5.1 task.py create --from-opendesign

**Effort**: Medium

Auto-generate a Trellis task from an OpenDesign REQ:
```
python3 ./.trellis/scripts/task.py create --from-opendesign REQ-001
```
This would read the REQ from prd.md, populate the task prd.md with REQ reference, deduce files from index.yaml, and set up implement.jsonl from context manifest.

### 5.2 Two-way REQ traceability

**Effort**: Medium

When a Trellis task is completed, update the corresponding OpenDesign REQ status. When a Trellis task references a REQ ID, link it in the OpenDesign index.

---

## Summary

| Priority | Item | Effort | Release |
|----------|------|--------|---------|
| P1 | Fix BUG-001 (Point B) | Small | v0.1.1 |
| P1 | Fix BUG-002 (Point C) | Small | v0.1.1 |
| P2 | /opendesign:discover | Medium | v0.2.0 |
| P2 | modules/ support | Medium | v0.2.0 |
| P2 | /opendesign:change | Medium | v0.2.0 |
| P2 | /opendesign:impact | Medium | v0.2.0 |
| P3 | Template localization | Small | v0.2.0 |
| P3 | Value hints | Trivial | v0.2.0 |
| P3 | Dry-run test suite | Medium | v0.2.0 |
| P3 | Reduce template duplication | Small | v0.2.0 |
| P4 | Gemini adapter | Medium | v0.3.0 |
| P4 | Cursor rules | Small | v0.3.0 |
| P4 | Copilot instructions | Small | v0.3.0 |
| P5 | Trellis create --from-opendesign | Medium | v0.3.0 |
| P5 | Two-way REQ traceability | Medium | v0.3.0 |
