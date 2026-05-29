# Next Step Recommendations: /opendesign:import v0.4 P1 Validation

**Date**: 2026-05-27

## Immediate Actions (before v0.4 release)

All 17 checkpoints passed with no bugs or blockers found. The implementation is ready for release. Recommended immediate actions:

1. **Functional smoke test**: Run `/opendesign:import` with a real `.md` file against a test `opendesign/` directory to validate the end-to-end flow (format check -> extraction -> clarification -> draft -> canonical write -> conflict handling). The spec files are correct, but live testing catches integration edge cases that static review cannot.

2. **Test with all supported formats**: `.txt`, `.md`, `.markdown` -- verify each triggers the extraction flow correctly.

3. **Test with unsupported formats**: `.pdf`, `.docx`, `.png` -- verify each produces the rejection message and stops immediately.

4. **Test error paths**: Non-existent file, empty file, uninitialized OpenDesign directory, missing `index.yaml`.

## v0.4 Release Preparation

Once the smoke test passes:

5. **Update RELEASE.md**: The v0.4 priority planning PRD notes that RELEASE.md `下一步计划` should be updated to reflect the actual v0.4 scope (P1 import, P1/P2 CI/PR, P2 REQ-016 multi-AI docs).

6. **Bump version**: Update `.claude-plugin/plugin.json` version from `0.3.0` to `0.4.0`.

7. **Write v0.4 release notes**: Document the `/opendesign:import` command as the headline feature, with the new frontmatter fields (`source_document`, `source_locator`, `confidence`, `needs_confirmation`) and the 8-step import workflow.

## Post-v0.4 Recommendations

8. **CI/PR check (P1/P2)**: Per the v0.4 planning PRD, CI/PR integration based on v0.3 impact and drift check is the next priority. If scope is too large, split to v0.4.1.

9. **REQ-016 multi-AI tool adapters (P2)**: Cursor rules + Copilot instructions. Pure documentation task that does not block P1.

10. **Drift check enhancement**: Explicitly postponed per the v0.4 PRD decision. Re-evaluate for v0.5.

11. **PDF/DOCX import (future)**: The format check and rejection message already provide clear conversion guidance. Full PDF/DOCX parsing remains out of scope for v0.4. Consider for a future release after the text import flow has been battle-tested.

## Validation Notes

- The three implementations (plugin skill, fallback skill, Codex agent) are highly consistent. No drift was detected between them.
- All PRD-defined degradation scenarios are covered in every implementation's degradation strategy table.
- The command dispatcher files follow the established OpenDesign pattern (prefer plugin, fallback to project-local).
- The Codex agent TOML follows correct TOML syntax and Codex agent conventions.
