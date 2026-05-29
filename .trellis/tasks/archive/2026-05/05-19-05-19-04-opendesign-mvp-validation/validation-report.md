# OpenDesign MVP Validation Report

**Date**: 2026-05-19
**Validator**: Claude (Implement Agent)
**Task**: 05-19-04-opendesign-mvp-validation

---

## Legend

| Status | Meaning |
|--------|---------|
| PASS | Requirement fully met |
| PASS* | Met with minor note (non-blocking) |
| FAIL | Requirement not met |
| BLOCKED | Cannot verify (external dependency) |

---

## 1. Claude Plugin Path

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 1.1 | plugin.json valid | Valid JSON, lists 2 skills + 1 command | `{"skills": ["opendesign-init", "opendesign-context"], "commands": ["opendesign/init"]}` | PASS | |
| 1.2 | opendesign-init skill exists | .claude-plugin/skills/opendesign-init/SKILL.md with frontmatter, 7 steps | File exists with `name: opendesign-init`, 7 numbered steps | PASS | |
| 1.3 | opendesign-context skill exists | .claude-plugin/skills/opendesign-context/SKILL.md with frontmatter, 6 steps | File exists with `name: opendesign-context`, 6 numbered steps | PASS | |
| 1.4 | init command references skills | .claude-plugin/commands/opendesign/init.md references plugin skill + fallback | Command file references `opendesign-init` plugin skill AND `.claude/skills/opendesign/init/SKILL.md` fallback | PASS | |
| 1.5 | Plugin skill can load opendesign-context | Plugin init skill Step 7 references opendesign-context | Step 7 line: "Before development, load context with opendesign-context" | PASS | |

---

## 2. Claude Project-Local Fallback

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 2.1 | Fallback init skill exists | `.claude/skills/opendesign/init/SKILL.md` with frontmatter, 7 steps | File exists, `name: init`, 7 steps, all templates match plugin | PASS | |
| 2.2 | Fallback context skill exists | `.claude/skills/opendesign/context/SKILL.md` with frontmatter, 6 steps | File exists, `name: context`, 6 steps, templates match plugin | PASS | |
| 2.3 | Fallback behavior matches plugin | Same 7-step flow, same templates, same rules | All templates, rules, and step structure match plugin version | PASS | Frontmatter names differ (`init` vs `opendesign-init`) which is correct for fallback |
| 2.4 | Fallback context points to local file | Step 7 improvement suggestion loads local context file | Line references `.claude/skills/opendesign/context/SKILL.md` as fallback path | PASS | |

---

## 3. Codex Adapter

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 3.1 | opendesign-init.toml valid | Valid TOML, multi_agent disabled, 7 steps | Valid TOML, `multi_agent=false`, `multi_agent_v2.enabled=false`, 7 steps | PASS | |
| 3.2 | opendesign-context.toml valid | Valid TOML, multi_agent disabled, 6 steps | Valid TOML, `multi_agent=false`, `multi_agent_v2.enabled=false`, 6 steps | PASS | |
| 3.3 | hooks.json valid | Valid JSON, has SessionStart hook | Valid JSON; SessionStart hook runs `opendesign-session-start.py` | PASS | |
| 3.4 | opendesign-session-start.py syntax | Valid Python, outputs hookSpecificOutput | Python compiles clean; JSON output has `hookSpecificOutput.hookEventName` and `hookSpecificOutput.additionalContext` | PASS | |
| 3.5 | AGENTS.md blocks | Has OPENDESIGN:START/END block | Both `<!-- OPENDESIGN:START -->` and `<!-- OPENDESIGN:END -->` present with guidance | PASS | TRELLIS block also present and intact |
| 3.6 | AGENTS.md content | Explains init/context, lists agents | Includes Quick Start, Key Rules (4), and agent file paths | PASS | |

---

## 4. No-Trellis Standalone Path

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 4.1 | Claude init produces correct files | 3 files in opendesign/ with correct schema | Dry-run test: prd.md, index.yaml, context/current.json all created with valid structure | PASS | Tested in temp directory |
| 4.2 | Codex init produces same 3 files | Same templates as Claude | Templates in both TOML agents match Claude templates exactly | PASS | Character-by-character match on all templates |
| 4.3 | prd.md has REQ-NNN format | `### REQ-001 <title>` heading | Confirmed: template has `### REQ-001 <Requirement Title>` with `**Priority**: P0`, `**Status**: Draft`, `**Acceptance Criteria**` | PASS | |
| 4.4 | index.yaml has required fields | version, updated, modules, requirements | Confirmed: all 4 fields present with correct placeholders | PASS | |
| 4.5 | context/current.json has all 9 fields | version, owner, active_change, affected_requirements, affected_modules, must_read, may_need, do_not_read_by_default, suggested_tasks | All 9 fields verified present | PASS | |
| 4.6 | AI reads must_read | Context skill says "Only load must_read" | All 3 context skills/agents state this rule | PASS | |
| 4.7 | AI does not auto-read unrelated | may_need not preloaded, do_not_read_by_default excluded | All 3 context skills/agents explicitly forbid preloading these | PASS | |
| 4.8 | No Trellis hints when absent | Trellis line only shown when .trellis/ exists | Init skill uses conditional: `test -d .trellis && ... \|\| ...` | PASS | |

---

## 5. Trellis Bridge (when .trellis/ present)

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 5.1 | Init shows Trellis hint when present | Step 7 appends Trellis suggestion | Both init variants show `python3 ./.trellis/scripts/task.py create "<title>"` when `.trellis/` is detected | PASS | |
| 5.2 | Init hint format matches bridge doc | Exact same command suggestion | Both match: `python3 ./.trellis/scripts/task.py create "<your task title>"` | PASS | |
| 5.3 | Context detects Trellis at Point B | Bridge doc says "already implemented" -- check active task, suggest creation | NOT IMPLEMENTED. Neither context skill nor agent has `test -d .trellis`, `task.py current --source`, or active task check during scope confirmation | FAIL | See bug BUG-001 |
| 5.4 | Context suggests tasks from suggested_tasks | Bridge doc says output suggested task titles | NOT IMPLEMENTED. Context skill/agent reads `suggested_tasks` from manifest but does not use it to suggest Trellis task creation | FAIL | Related to BUG-001 |
| 5.5 | Context detects Trellis after dev (Point C) | Suggests `task.py add-context` | Partially implemented. Context skill says "If `.trellis/` exists, suggest that the user may want to update their Trellis task's context" but does not provide the full `task.py add-context` command syntax | FAIL | See bug BUG-002 |
| 5.6 | Bridge document complete | Covers all 4 sections | Yes: Detection Logic, implement.jsonl Mapping, Task Creation Hints, REQ ID Convention, Constraints | PASS* | Section 1.1 claims Point B is implemented but it is not (BUG-001) |

---

## 6. No-Overwrite Protection

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 6.1 | All-files-exist detection | Stop and report "already initialized" | Step 1 checks all 3 files; if all exist, stops | PASS | |
| 6.2 | Partial-missing handling | Only create missing files | Step 1 behavior: "If the directory exists but some files are missing, ask whether to create only the missing files" | PASS | |
| 6.3 | prd.md no-overwrite | Never overwrite existing prd.md | Rule stated: "Never overwrite an existing file unless the user explicitly approves it" | PASS | |
| 6.4 | index.yaml no-overwrite | Never overwrite existing index.yaml | Same rule covers all files | PASS | |
| 6.5 | context/current.json no-overwrite | Never overwrite existing current.json | Same rule covers all files | PASS | |
| 6.6 | Codex agent matches Claude | Same no-overwrite rules | Codex agent has identical rules text | PASS | |

---

## 7. must_read Context Isolation

| # | Test | Expected | Actual | Status | Notes |
|---|------|----------|--------|--------|-------|
| 7.1 | Only load must_read (Claude) | Explicit rule in context skill | Rule present in Step 4 and Reference section | PASS | |
| 7.2 | Only load must_read (Codex) | Explicit rule in context agent | Rule present in Step 4 and Reference section | PASS | |
| 7.3 | Do NOT preload may_need | Explicit rule | "Do NOT preload files from may_need" found in all 3 context implementations | PASS | |
| 7.4 | Do NOT auto-read excluded | Explicit rule for do_not_read_by_default | Cross-Module Discovery section: "Inform the user but do NOT load them automatically" | PASS | |
| 7.5 | Scope confirmation required | Step 6 asks user to confirm | All 3: "Ask the user to confirm the scope before proceeding. Do NOT start coding until the user confirms." | PASS | |
| 7.6 | Cross-module discovery rules | Explain, request, never auto-load excluded | Full logic: Pause + explain -> request permission for may_need -> inform for excluded | PASS | |

---

## Summary

| Area | Pass | Fail | Blocked |
|------|------|------|---------|
| 1. Claude Plugin Path | 5 | 0 | 0 |
| 2. Claude Fallback | 4 | 0 | 0 |
| 3. Codex Adapter | 6 | 0 | 0 |
| 4. No-Trellis Standalone | 8 | 0 | 0 |
| 5. Trellis Bridge | 2 | 3 | 0 |
| 6. No-Overwrite Protection | 6 | 0 | 0 |
| 7. must_read Context Isolation | 6 | 0 | 0 |
| **Total** | **37** | **3** | **0** |

**Overall**: 37/40 tests pass. 3 failures in the Trellis Bridge area related to incomplete implementation of context-loading-time Trellis detection (Point B and Point C per the bridge document).
