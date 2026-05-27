# Bug List: /opendesign:import v0.4 P1 Validation

**Date**: 2026-05-27
**Severity scale**: P0 (release blocker), P1 (high), P2 (medium), P3 (low)

## Result

No bugs found.

All 17 checkpoints passed validation against `.trellis/tasks/archive/2026-05/05-22-05-22-v0-4-priority-planning/prd.md`. The three implementation files (plugin skill, fallback skill, Codex agent) and the two command dispatchers (plugin command, fallback command) are internally consistent and conform to the spec.

### Design Observations (not bugs)

These are intentional design choices, not defects:

1. **Chinese vs. English**: The PRD spec was written in Chinese (e.g., rejection message placeholders in Chinese), but the implementation files use English. This is a deliberate localization choice since the project targets English-speaking AI tools (Claude Code, Codex).

2. **Codex `@agent` syntax**: The Codex agent TOML uses `@opendesign-import` and `@opendesign-init` notation in its developer instructions instead of `/opendesign:import` and `/opendesign:init`. This is correct -- Codex dispatches agents via `@agent-name`, while Claude Code uses `/command:name`.

3. **Fallback skill lacks explicit unsupported format table**: The plugin skill (line 72) lists all unsupported formats explicitly (`.pdf`, `.doc`, `.docx`, `.pages`, `.png`, `.jpg`, `.gif`, `.webp`). The fallback skill and Codex agent describe unsupported formats implicitly via the rejection message text ("PDF, Word, or scanned documents") rather than an explicit table. Behavior is identical -- any non-`.txt`/`.md`/`.markdown` extension is rejected with the full conversion hint message.

4. **Pages conversion hint in implementation but not PRD**: The implementations include "Pages: Export as plain text" in their conversion suggestions. The PRD spec lists `.pages` as unsupported but does not include a Pages-specific conversion hint in its Chinese rejection message. This is a UX improvement, not a deviation.
