# Validation Report: /opendesign:import v0.4 P1

**Date**: 2026-05-27
**Validator**: Implement Agent (trellis-implement)
**Spec**: `.trellis/tasks/archive/2026-05/05-22-05-22-v0-4-priority-planning/prd.md`

## Summary

| Total | Pass | Fail | Skip |
|-------|------|------|------|
| 17    | 17   | 0    | 0    |

---

## 1. Format Support

### CP-1: `.txt` import supported

**Result**: PASS

**Evidence**:
- Plugin skill (`.claude-plugin/skills/opendesign-import/SKILL.md`), line 71: `Supported: .txt, .md, .markdown`
- Fallback skill (`.claude/skills/opendesign/import/SKILL.md`), line 79: `Supported formats: .txt, .md, .markdown`
- Codex agent (`.codex/agents/opendesign-import.toml`), line 38: `.txt, .md, .markdown -- proceed to Step 3`

---

### CP-2: `.md` import supported

**Result**: PASS

**Evidence**:
- Same as CP-1. All three platform implementations list `.md` as supported in their format check steps.

---

### CP-3: `.markdown` import supported

**Result**: PASS

**Evidence**:
- Same as CP-1. All three platform implementations list `.markdown` as supported in their format check steps.

---

### CP-4: `.pdf`/`.docx`/`.png` rejected with full conversion hint message

**Result**: PASS

**Evidence**:
- Plugin skill, line 72: Unsupported list includes `.pdf`, `.doc`, `.docx`, `.pages`, `.png`, `.jpg`, `.gif`, `.webp`
- Plugin skill, lines 82-96: Full rejection message template with four conversion suggestions (Word, PDF text-based, PDF scanned, Pages), matching PRD spec section 1 format requirements
- Fallback skill, lines 89-103: Same rejection message with conversion suggestions
- Codex agent, lines 44-58: Same rejection message with conversion suggestions (uses `@opendesign-import` notation per Codex convention)
- PRD spec section 9 AC line 3: `.pdf` / `.doc` / `.docx` / `.pages` / images -- stop with full conversion message -- satisfied

**Notes**: The implementations add "Pages" to the conversion suggestions, which aligns with the spec listing `.pages` as unsupported. The Codex agent uses `@opendesign-import` instead of `/opendesign:import` in its prompt, which is correct per Codex platform conventions.

---

## 2. Import Draft

### CP-5: `opendesign/imports/<date>/` directory structure with source.md + import-report.md + drafts/

**Result**: PASS

**Evidence**:
- Plugin skill, lines 12-19: Directory tree showing `source.md`, `import-report.md`, `drafts/REQ-candidate-001.md`
- Plugin skill, Step 6.1 (line 273): `mkdir -p opendesign/imports/<YYYY-MM-DD>/drafts`
- Plugin skill, Step 6.2 (line 278-279): `cp <source-file-path> opendesign/imports/<YYYY-MM-DD>/source.md`
- Plugin skill, Step 6.3 (line 284): Creates `import-report.md` with full template
- Plugin skill, Step 6.4 (line 314): Writes `drafts/REQ-candidate-NNN.md` files
- Fallback skill: Same structure in Steps 6.1-6.4 (lines 242-332)
- Codex agent: Same structure in Steps 6.1-6.4 (lines 172-235)

---

### CP-6: Candidate IDs use `REQ-candidate-NNN` format

**Result**: PASS

**Evidence**:
- Plugin skill, line 199: `Temporary ID: REQ-candidate-NNN (sequential, starting from 001 within this session)`
- Plugin skill, line 304: Table header shows `REQ-candidate-001`
- Plugin skill, line 318 (frontmatter template): `id: REQ-candidate-NNN`
- Plugin skill, line 356: `id uses REQ-candidate-NNN temporary numbering (session-scoped, starting from 001)`
- Fallback skill, line 190: `temporary ID (REQ-candidate-NNN)`
- Fallback skill, line 328: Rule `id uses REQ-candidate-NNN temporary numbering (session-scoped, start at 001)`
- Codex agent, line 132: `REQ-candidate-NNN IDs (session-scoped, sequential from 001)`
- Codex agent, line 232: Rule `id uses REQ-candidate-NNN (session-scoped, start at 001)`

---

### CP-7: Draft phase does NOT modify `requirements/`, `prd.md`, `index.yaml`, or `context/current.json`

**Result**: PASS

**Evidence**:
- Plugin skill, line 362: `This step does NOT modify opendesign/requirements/, opendesign/prd.md, opendesign/index.yaml, or opendesign/context/current.json`
- Plugin skill, line 379: `No files in opendesign/requirements/ have been modified yet.`
- Fallback skill, line 332: `This step does NOT modify requirements/, prd.md, index.yaml, or context/current.json.`
- Fallback skill, line 347: `No files in opendesign/requirements/ have been modified yet.`
- Codex agent, line 235: `Do NOT modify requirements/, prd.md, index.yaml, or context/current.json.`
- Codex agent, line 247: `No files in opendesign/requirements/ have been modified yet.`

---

## 3. Canonical Write

### CP-8: After user confirmation, writes canonical `requirements/REQ-NNN-<slug>.md`

**Result**: PASS

**Evidence**:
- Plugin skill, Step 7.6 (lines 451-481): Full canonical REQ file template at `opendesign/requirements/REQ-NNN-<slug>.md`
- Plugin skill, line 484: `id: canonical REQ-NNN (not candidate-NNN)`
- Fallback skill, Step 7.6 (lines 402-432): Same canonical write template
- Codex agent, Step 7.5 (lines 275-305): Same canonical write template
- All three require explicit user confirmation before writing (plugin skill lines 408-411; fallback skill lines 376-377; Codex agent lines 258-260)

---

### CP-9: Updates prd.md summary view (REQ overview table)

**Result**: PASS

**Evidence**:
- Plugin skill, lines 492-500: `Append rows to the REQ Overview table in opendesign/prd.md` with row format `| REQ-NNN | <title> | draft | <priority> | <module> |`
- Plugin skill also handles edge case: `If prd.md does not exist or has no overview table, create one from the index.`
- Fallback skill, lines 441-443: Same behavior
- Codex agent, lines 307-309: Same behavior

---

### CP-10: Updates index.yaml (requirements list)

**Result**: PASS

**Evidence**:
- Plugin skill, lines 502-514: Appends entries to `requirements` list in `opendesign/index.yaml` with id, title, module, status, priority fields. Updates `updated` field.
- Fallback skill, lines 445-447: Same behavior
- Codex agent, lines 311-313: Same behavior

---

### CP-11: Updates context/current.json (must_read)

**Result**: PASS

**Evidence**:
- Plugin skill, lines 516-524: Appends new REQ paths to `must_read` in `opendesign/context/current.json`. Preserves all other keys and existing entries.
- Plugin skill degradation table, line 612: If `context/current.json` missing, skip context update and note in report.
- Fallback skill, lines 449-451: Same behavior
- Fallback skill degradation table, line 537: Same edge case handling
- Codex agent, lines 315-317: Same behavior
- Codex agent degradation table, line 393: Same edge case handling

---

## 4. Traceability Fields

### CP-12: Four frontmatter fields present: `source_document`, `source_locator`, `confidence`, `needs_confirmation`

**Result**: PASS

**Evidence**:
- Plugin skill, line 36: `Canonical REQ files get four new frontmatter fields: source_document, source_locator, confidence, needs_confirmation.`
- Plugin skill, candidate template, lines 324-327: All four fields present in YAML frontmatter
- Plugin skill, canonical template, lines 464-467: All four fields present in canonical frontmatter
- Plugin skill, lines 483-486: Explicit rules for frontmatter field handling: `source_document, source_locator, confidence, needs_confirmation: carried forward from candidate draft`
- Fallback skill, lines 46, 296-299, 415-418: Equivalent evidence
- Codex agent, lines 20, 200-203, 288-291: Equivalent evidence

---

### CP-13: confidence=low/medium drives needs_confirmation=true

**Result**: PASS

**Evidence**:
- Plugin skill, lines 190-194 (confidence table):
  - `high`: Title, AC, priority, module all explicitly extracted -> `needs_confirmation: false`
  - `medium`: 1-2 items missing or ambiguous -> `needs_confirmation: true`
  - `low`: 3+ items missing or ambiguous, or content < 50 chars -> `needs_confirmation: true`
- Plugin skill, lines 468-472: `confidence: low or confidence: medium -> needs_confirmation default true; confidence: high -> needs_confirmation default false`
- Fallback skill, lines 182-186: Same confidence table
- Codex agent, lines 126-128: Same confidence table
- PRD spec section 8, lines 460-464: Exact same confidence/needs_confirmation mapping -- matched

---

## 5. Conflict Handling

### CP-14: Conflict handling recommends actions only, does NOT auto-merge or auto-skip

**Result**: PASS

**Evidence**:
- Plugin skill, line 33 (rules): `Conflict resolution requires explicit user choice per conflict. Never auto-merge or auto-skip.`
- Plugin skill, line 585 (critical rule): `Never auto-merge, auto-skip, or auto-resolve any conflict. Every conflict must be confirmed by the user individually. User may batch-approve, but must explicitly authorize each action.`
- Plugin skill, Step 8.3 (lines 579-583): All four resolution actions (Merge, Skip, Create new REQ, Manual adjustment) require user choice.
- Plugin skill, Section 8.2 (lines 562-575): Conflict presentation format shows "Options: Merge / Skip / Create new REQ / Manual adjustment" -- user must pick.
- Fallback skill, line 512: `Never auto-merge, auto-skip, or auto-resolve. Every conflict must be confirmed by the user individually.`
- Codex agent, line 370: `Never auto-resolve. Every conflict must be confirmed by the user.`
- PRD spec section 7, line 386: `冲突不自动合并、不自动跳过。AI 只能推荐动作，用户必须显式确认` -- matched

---

### CP-15: Duplicate source_document import detected and warned

**Result**: PASS

**Evidence**:
- Plugin skill, Step 7.5 (lines 437-449): Checks if existing canonical REQ files have `source_document` matching current import source. Presents warning listing existing REQs with titles. Asks user before proceeding.
- Plugin skill, line 449: `Ask user whether to continue or skip. Do not auto-skip.`
- Fallback skill, Step 7.5 (lines 397-400): Same duplicate detection and warning behavior
- Codex agent, Step 7.4 (lines 271-273): `Check for source document duplicates (existing REQs with same source_document field) -- warn if found`
- PRD spec section 6, lines 367-378: Describes idempotency check -- matched
- PRD spec AC line 7 (section 9): `同一 source_document 重复导入时提示而非直接覆盖` -- matched

---

## 6. Platform Coverage

### CP-16: Claude Code plugin + fallback paths both usable

**Result**: PASS

**Evidence**:

| Platform Path | File | Exists |
|---------------|------|--------|
| Plugin skill | `.claude-plugin/skills/opendesign-import/SKILL.md` | Yes |
| Plugin command | `.claude-plugin/commands/opendesign/import.md` | Yes |
| Fallback skill | `.claude/skills/opendesign/import/SKILL.md` | Yes |
| Fallback command | `.claude/commands/opendesign/import.md` | Yes |

- `plugin.json`, line 11: Lists `"opendesign-import"` in skills array
- `plugin.json`, line 22: Lists `"opendesign/import"` in commands array
- Plugin command (line 11): `Load opendesign-import when the OpenDesign plugin is installed.`
- Plugin command (line 15): `Load .claude/skills/opendesign/import/SKILL.md and follow it step by step.`
- Plugin command (line 17): `Do not mix plugin and fallback skills in the same run.`
- Fallback command mirrors the same dispatch pattern
- Both command files (`.claude-plugin/commands/opendesign/import.md` and `.claude/commands/opendesign/import.md`) have identical content

**Notes**: The command files act as routers: they prefer the installed plugin skill, falling back to the project-local `.claude/skills/opendesign/import/SKILL.md`. This is the established OpenDesign pattern across all commands (init, prd, review, etc.).

---

### CP-17: Codex agent TOML structure correct

**Result**: PASS

**Evidence**:
- `name = "opendesign-import"` (line 1) -- required field, present
- `description = "..."` (line 2) -- required field, present, describes import workflow including all 4 traceability fields
- `sandbox_mode = "workspace-write"` (line 3) -- required field, present, correct for write operations
- `developer_instructions = """..."""` (lines 5-412) -- required field, present, contains complete 8-step import workflow with degradation strategy
- `[features]` section (line 414):
  - `multi_agent = false` (line 415) -- correct, import agent is single-agent workflow
- `[features.multi_agent_v2]` subsection (line 417):
  - `enabled = false` (line 418) -- correct, v2 multi-agent not used

**TOML format**: Valid TOML syntax with proper sections (`[features]`, `[features.multi_agent_v2]`), key-value pairs, and triple-quoted multi-line string for developer instructions.

