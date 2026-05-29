# OpenDesign v0.4.0 Release

## Goal

Execute v0.4.0 release preparation. No new features. Verify consistency, generate release notes, and tag if ready.

## Scope

1. **Import completeness check** — confirm `/opendesign:import` is implemented and 17/17 PASS.
2. **Docs consistency** — verify README.md, RELEASE.md are up-to-date.
3. **Cross-reference audit** — version numbers, plugin.json, install instructions, command lists across all files.
4. **Adapter integrity** — Claude plugin / fallback / Codex adapter availability.
5. **v0.4.0 release notes** — standalone document summarizing v0.4.0.
6. **Git tag v0.4.0** — if repo state allows.

## Out of Scope

- CI/PR check implementation
- REQ-016 multi-AI adapter docs
- Drift check enhancement

## Acceptance Criteria

- All existing import files present and consistent across 3 platforms
- No version number or command list drift between README.md, RELEASE.md, plugin.json, AGENTS.md
- v0.4.0 release notes written and reviewed
- v0.4.0 tag created if clean
