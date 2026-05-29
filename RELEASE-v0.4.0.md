# OpenDesign v0.4.0 Release

**Release Date**: 2026-05-27

v0.4 is a feature release focused on import capability -- `/opendesign:import` lets you bring existing requirement documents (.txt, .md, .markdown) into OpenDesign with structured extraction, clarification interviews, conflict detection, and full source traceability.

---

## Version Highlight

### /opendesign:import -- Import Existing Requirement Documents

A standalone entry point for importing external requirement documents into the OpenDesign structured format. This was the P1 item from the v0.4 priority plan, now complete and verified (17/17 acceptance checks PASS, 0 known bugs, 0 release blockers).

The import flow covers 8 steps:

1. **Parse command** -- accepts one file-path argument
2. **Format validation** -- `.txt`, `.md`, `.markdown` proceed; `.pdf`, `.docx`, `.pages`, images are rejected with conversion guidance
3. **Read source document** -- full content analysis with large-file (>500 KB) warning
4. **Extract candidate requirements** -- boundary detection, title extraction, priority recognition (P0-P3), module matching against existing `index.yaml`, AC extraction, confidence scoring (high/medium/low)
5. **Clarification interview** -- max 5 questions per round, each with default recommendation and rationale, 2-4 options; user can end early
6. **Generate import draft** -- writes to `opendesign/imports/<YYYY-MM-DD>/` (source copy, import report, candidate drafts with `REQ-candidate-NNN` IDs); never touches `requirements/` until confirmed
7. **Write canonical REQ files** -- after explicit user confirmation, assigns `REQ-NNN` IDs, derives kebab-case slugs, writes to `opendesign/requirements/`, updates `prd.md`, `index.yaml`, and `context/current.json`
8. **Handle conflicts** -- title similarity >80%, source_document duplicates, ID collisions; user must confirm each conflict resolution action (merge, skip, create new, manual adjustment)

Key design principles:
- **Two checkpoints** requiring user confirmation: after draft generation (Step 6) and before canonical write (Step 7)
- **Never auto-resolve** conflicts -- every conflict must be confirmed by the user
- **Never overwrite** existing REQ files without explicit user approval
- **Full source traceability** through `source_document`, `source_locator`, `confidence`, and `needs_confirmation` frontmatter fields
- **Idempotent** -- re-importing the same source detects existing REQs via `source_document` and warns

### Three-Platform Coverage

`/opendesign:import` is available across all supported platforms:

| Platform | Component | Path |
|----------|-----------|------|
| Claude Code (plugin) | Skill | `.claude-plugin/skills/opendesign-import/SKILL.md` |
| Claude Code (plugin) | Command | `.claude-plugin/commands/opendesign/import.md` |
| Fallback | Skill | `.claude/skills/opendesign/import/SKILL.md` |
| Fallback | Command | `.claude/commands/opendesign/import.md` |
| Codex | Agent | `.codex/agents/opendesign-import.toml` |

---

## Command List

| Command | Purpose | Read-only | Change |
|---------|---------|-----------|--------|
| `/opendesign:init` | Initialize the `opendesign/` directory structure | No | -- |
| `/opendesign:discover` | Scan the project, identify modules, detect owners | No | v0.3: owner auto-detect |
| `/opendesign:prd` | Generate REQ files and summary PRD | No | v0.3: canonical REQ files |
| `/opendesign:review` | Review requirements for quality and consistency | Yes | -- |
| `/opendesign:advise` | Evaluate proposed changes before committing | Yes | -- |
| `/opendesign:change` | Record a change and auto-run impact analysis | No | v0.3: auto impact |
| `/opendesign:impact` | Analyze the impact radius of a change | Yes | -- |
| `/opendesign:check` | AC coverage check (requirement-code drift) | Yes | **v0.3 新增** |
| `/opendesign:migrate` | Migrate old embedded REQ chapters to individual files | No | **v0.3 新增** |
| `/opendesign:import` | Import requirements from .txt/.md/.markdown files | No | **v0.4 新增** |
| `opendesign-context` | Load requirements context for current task (skill trigger) | Yes | v0.3: REQ file structure |

Usage reference:

- **New project starting**: init -> discover -> prd
- **Upgrade from v0.2**: migrate
- **Import existing requirements**: import path/to/doc.md
- **Quality review**: review
- **Change assessment**: advise
- **Confirm change**: change (auto impact)
- **Post-change analysis**: impact (standalone)
- **Post-dev verification**: check
- **Pre-coding context**: context (auto-load dependencies)

---

## Usage Examples

### Import a Markdown requirements document

```
/opendesign:import docs/external-requirements.md
```

The AI reads the document, extracts candidate requirements, asks clarifying questions (title missing, priority unmarked, AC empty, module unmatched, suspected duplicates), generates an import draft under `opendesign/imports/<YYYY-MM-DD>/`, and waits for your confirmation before writing canonical REQ files.

### Import a plain text requirements document

```
/opendesign:import specs/requirements.txt
```

Same flow applies -- `.txt` files are fully supported.

### Unsupported format rejection

```
/opendesign:import specs/requirements.pdf
```

Output:
> /opendesign:import only supports .txt, .md, and .markdown files.
> Detected file: specs/requirements.pdf (format: .pdf)
>
> Please convert PDF, Word, or scanned documents to Markdown or plain text before importing.
>
> Conversion suggestions:
>  - Word documents: Save as .txt (UTF-8), or copy all content to a .md file
>  - PDF (text-based): Copy all text to a .md file, or use a local PDF-to-text tool
>  - PDF (scanned): Use OCR software to extract text, then save as .txt or .md
>  - Pages: Export as plain text, then save as .txt or .md
>
> After conversion, re-run:
>  /opendesign:import <converted-file-path>

Stops immediately -- no files created, no extraction flow entered.

---

## Release Notes (v0.3.0 recap)

v0.3.0 (2026-05-22) established the foundation this import feature builds on:

- **Atomic requirement files**: each REQ as an independent file with YAML frontmatter + Markdown body
- **change -> impact auto-linkage**: `/opendesign:change` auto-triggers impact analysis
- **Requirement drift check (REQ-013)**: `/opendesign:check` for AC coverage
- **Marketplace install experience**: plugin.json metadata, install via `/plugin install opendesign`
- **Owner auto-detect**: `/opendesign:discover` scans `git log` for recent committers

---

## Known Limitations

The following are not addressed in v0.4.0:

- **CI/PR integration**: no automatic requirement review or drift detection in CI pipelines or PR checks
- **Multi-AI tool adapter docs (REQ-016)**: Cursor rules, Copilot instructions, and other platform adapters not yet documented
- **Drift check automation**: `/opendesign:check` is report-only; no automatic code fixes, no CI gating, no REQ status consistency checks
- **REQ-level owner**: ownership.yaml maps at module granularity only; REQ frontmatter `owner_override` field is reserved but not automatically populated
- **Marketplace review**: plugin.json is complete, but marketplace listing has not been submitted or reviewed
- **Unsupported document formats**: import accepts only `.txt`, `.md`, `.markdown`; PDF, Word, Pages, images, and other binary formats are rejected with conversion guidance

---

## Next Steps

### v0.4.1 Candidates

- **CI/PR check integration**: run `/opendesign:check` or impact analysis in CI pipelines, flag requirement-code drift in PR reviews

### v0.5 Candidates

- **REQ-016 multi-AI adapter documentation**: generate Cursor rules, Copilot instructions, and other platform-specific guidance
- **Drift check enhancement**: automated fix suggestions, CI gating support, REQ status consistency validation
- **REQ-level owner assignment**: automatic population of `owner_override` from git blame on `related_files`

---

## Verification

v0.4.0 release preparation audit results (2026-05-27):

### Import Completeness -- PASS

All 5 import files present:
- `.claude-plugin/skills/opendesign-import/SKILL.md` -- present
- `.claude/skills/opendesign/import/SKILL.md` -- present
- `.codex/agents/opendesign-import.toml` -- present
- `.claude-plugin/commands/opendesign/import.md` -- present
- `.claude/commands/opendesign/import.md` -- present
- plugin.json `skills` includes `opendesign-import` -- present
- plugin.json `commands` includes `opendesign/import` -- present

### Cross-Reference Audit -- PASS with Notes

- **README.md**: import command in table (row 10 of 10), import in Recommended Flow section, import in Quick Start section, plugin + fallback in Install section -- all present
- **RELEASE.md**: Current Status (2026-05-27) correctly shows import as completed (17/17 PASS), future plans table marks import as completed
- **plugin.json**: skills array = 11, commands array = 10 (correct -- context is a skill only, not a slash command), version updated to 0.4.0
- **AGENTS.md**: OpenDesign section mentions only `opendesign-init` and `opendesign-context` agents (frozen from v0.1 era). Flagged for future update -- add opendesign-discover, opendesign-prd, opendesign-review, opendesign-advise, opendesign-change, opendesign-impact, opendesign-migrate, opendesign-check, opendesign-import agents. Not a release blocker.

### Adapter Integrity -- PASS

All three full-workflow platforms (plugin skill, fallback skill, Codex agent) contain:
- `needs_confirmation` frontmatter field -- present
- `source_document` frontmatter field -- present
- `confidence` scoring -- present
- Conflict detection and resolution rules -- present
- Format validation (supported/unsupported) -- present
- 8-step import flow -- present

Plugin command and fallback command are routing documents (not full workflow), consistent by design.

### Git Status

```
?? .codex/hooks/__pycache__/
?? .trellis/tasks/05-27-05-27-v0-4-release/
```

Clean -- only `.trellis/` task working directory and `.codex/hooks/__pycache__/`. No modified tracked files besides the intentional `plugin.json` version bump.

### Tag Recommendation

**Recommend: `git tag v0.4.0`**

The repository is in a clean state for tagging. The only tracked-file change is `plugin.json` version 0.3.0 -> 0.4.0 (part of this release preparation). All import implementations are complete, verified, and consistent across platforms.
