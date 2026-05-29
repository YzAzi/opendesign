# OpenDesign v0.2 End-to-End Validation Report

Date: 2026-05-21
Validator: trellis-implement agent (audit only — no files modified)

---

## Audit Summary

| Dimension | Status | Notes |
|-----------|--------|-------|
| A. File Completeness | PASS | 24 command files (6 commands x 4 platforms) all present and non-empty |
| B. Cross-Platform Consistency | PASS | Same step count, degradation scenarios, output structure across all 3 platforms |
| C. TOML Correctness (Codex) | PASS | All 6 agents have name, description, sandbox_mode, developer_instructions, [features] |
| D. Skill Frontmatter | PASS | All 12 skills (6 plugin + 6 fallback) have name and description in YAML frontmatter |
| E. Degradation Strategy | PASS | All 6 commands have degradation tables covering no-opendesign, no-index, no-prd, no-modules scenarios |
| F. Trellis Detection | PARTIAL | **1 FAIL**: review command missing Trellis detection (all 3 platforms) |
| G. "下一步建议" | PASS | All 6 commands output Chinese next steps |
| H. Sandbox Mode Audit | PASS | All 8 Codex agents have correct sandbox_mode (write for writers, read for readers) |
| I. modules/ <-> index.yaml | PASS | Module template fields match index.yaml schema fields |
| J. context/current.json Isolation | PASS | must_read/may_need/do_not_read_by_default mechanism implemented and referenced |
| K. No-Trellis Path | PASS | All Trellis-gated commands use `test -d .trellis` guard; core behavior identical without Trellis |
| L. Review/Advise Boundary | PASS | Clear distinction: review = document audit (Error/Warning/Info), advise = idea assessment (feasibility/impact/alternatives) |

**Overall: 11 PASS, 1 PARTIAL (Minor bug)**

---

## Dimension A: File Completeness

**Result: PASS**

All 24 command files exist and have substantial content (far exceeding the 100-line minimum for skills/agents). Command stubs are intentionally lightweight routing files (~35-41 lines each) and correctly delegate to their respective skill files.

### Command Files Verified

| Command | Plugin Skill | Fallback Skill | Command Stub | Codex Agent |
|---------|-------------|----------------|-------------|-------------|
| discover | `.claude-plugin/skills/opendesign-discover/SKILL.md` (~413 lines) | `.claude/skills/opendesign/discover/SKILL.md` (~413 lines) | `.claude-plugin/commands/opendesign/discover.md` (~35 lines) | `.codex/agents/opendesign-discover.toml` (~404 lines) |
| prd | `.claude-plugin/skills/opendesign-prd/SKILL.md` (~338 lines) | `.claude/skills/opendesign/prd/SKILL.md` (~338 lines) | `.claude-plugin/commands/opendesign/prd.md` (~38 lines) | `.codex/agents/opendesign-prd.toml` (~344 lines) |
| review | `.claude-plugin/skills/opendesign-review/SKILL.md` (~278 lines) | `.claude/skills/opendesign/review/SKILL.md` (~278 lines) | `.claude-plugin/commands/opendesign/review.md` (~38 lines) | `.codex/agents/opendesign-review.toml` (~272 lines) |
| advise | `.claude-plugin/skills/opendesign-advise/SKILL.md` (~339 lines) | `.claude/skills/opendesign/advise/SKILL.md` (~339 lines) | `.claude-plugin/commands/opendesign/advise.md` (~40 lines) | `.codex/agents/opendesign-advise.toml` (~329 lines) |
| change | `.claude-plugin/skills/opendesign-change/SKILL.md` (~478 lines) | `.claude/skills/opendesign/change/SKILL.md` (~478 lines) | `.claude-plugin/commands/opendesign/change.md` (~41 lines) | `.codex/agents/opendesign-change.toml` (~471 lines) |
| impact | `.claude-plugin/skills/opendesign-impact/SKILL.md` (~462 lines) | `.claude/skills/opendesign/impact/SKILL.md` (~466 lines) | `.claude-plugin/commands/opendesign/impact.md` (~40 lines) | `.codex/agents/opendesign-impact.toml` (~452 lines) |

### Init + Context Files (existing infrastructure)

| File | Present | Content |
|------|---------|---------|
| `.claude-plugin/skills/opendesign-init/SKILL.md` | YES | ~195 lines |
| `.claude-plugin/skills/opendesign-context/SKILL.md` | YES | ~216 lines |
| `.codex/agents/opendesign-init.toml` | YES | ~229 lines |
| `.codex/agents/opendesign-context.toml` | YES | ~225 lines |

---

## Dimension B: Cross-Platform Consistency

**Result: PASS**

### Step Count Comparison

| Command | Plugin Steps | Fallback Steps | Codex Steps | Match |
|---------|-------------|---------------|-------------|-------|
| discover | 8 | 8 | 8 | YES |
| prd | 9 | 9 | 9 | YES |
| review | 5 | 5 | 5 | YES |
| advise | 6 | 6 | 6 | YES |
| change | 11 | 11 | 11 | YES |
| impact | 9 | 9 | 9 | YES |

### Platform-Specific References

- **Plugin skills**: Use `/opendesign:X` slash command format (e.g., `/opendesign:init`, `/opendesign:prd`) — PASS
- **Fallback skills**: Use both `/opendesign:X` and path references like `.claude/skills/opendesign/init/SKILL.md` — PASS
- **Codex agents**: Use `@opendesign-X` agent reference format (e.g., `@opendesign-init`, `@opendesign-discover`) — PASS
- **Command stubs**: Reference plugin skill by name with fallback to project-local path — PASS

### Degradation Scenarios

All 6 commands have identical degradation scenario tables across plugin, fallback, and Codex platforms. Only the command/agent references differ by platform (slash vs @agent syntax).

---

## Dimension C: TOML Correctness (Codex Agents)

**Result: PASS**

All 6 Codex `.toml` files contain the required fields:

| Agent | name | description | sandbox_mode | developer_instructions | [features] multi_agent=false | [features.multi_agent_v2] enabled=false |
|-------|------|-------------|-------------|----------------------|---------------------------|--------------------------------------|
| opendesign-discover | YES | YES | workspace-write | YES | YES | YES |
| opendesign-prd | YES | YES | workspace-write | YES | YES | YES |
| opendesign-review | YES | YES | workspace-read | YES | YES | YES |
| opendesign-advise | YES | YES | workspace-read | YES | YES | YES |
| opendesign-change | YES | YES | workspace-write | YES | YES | YES |
| opendesign-impact | YES | YES | workspace-read | YES | YES | YES |

### Sandbox Mode Verification

| Agent | Behavior | sandbox_mode | Correct? |
|-------|----------|-------------|----------|
| discover | Writes module files, updates index.yaml | workspace-write | YES |
| prd | Writes prd.md, updates index.yaml, updates context/current.json | workspace-write | YES |
| review | Read-only audit, produces report only | workspace-read | YES |
| advise | Read-only assessment, produces report only | workspace-read | YES |
| change | Writes change record, updates prd.md/modules/index.yaml | workspace-write | YES |
| impact | Read-only dependency graph analysis, produces report only | workspace-read | YES |

---

## Dimension D: Skill Frontmatter Correctness

**Result: PASS**

### Plugin Skills

| Skill | name field | description field |
|-------|-----------|-------------------|
| opendesign-discover | `opendesign-discover` | Specific, actionable description (~180 chars) |
| opendesign-prd | `opendesign-prd` | Specific, actionable description (~350 chars) |
| opendesign-review | `opendesign-review` | Specific, actionable description (~300 chars) |
| opendesign-advise | `opendesign-advise` | Specific, actionable description (~300 chars) |
| opendesign-change | `opendesign-change` | Specific, actionable description (~280 chars) |
| opendesign-impact | `opendesign-impact` | Specific, actionable description (~300 chars) |

### Fallback Skills

| Skill | name field | description field |
|-------|-----------|-------------------|
| discover | `discover` | Specific, actionable (~150 chars) |
| prd | `prd` | Specific, actionable (~200 chars) |
| review | `review` | Specific, actionable (~200 chars) |
| advise | `advise` | Specific, actionable (~200 chars) |
| change | `change` | Specific, actionable (~200 chars) |
| impact | `impact` | Specific, actionable (~200 chars) |

All descriptions are specific and actionable (not generic placeholders).

---

## Dimension E: Degradation Strategy

**Result: PASS**

All 6 commands have comprehensive degradation strategy reference tables across all 3 platforms. Each table covers at minimum:

| Scenario | Covered by |
|----------|-----------|
| No `opendesign/` directory | All 6 commands — Stop, tell user to run init first |
| `index.yaml` missing or corrupted | All 6 commands — Stop, tell user to run init to repair |
| `prd.md` missing | review, advise, change, impact — Warn and continue with limitations |
| No `modules/` directory | prd, discover, review, advise, change, impact — Note limitation and suggest discover |
| No `changes/` directory | change — Create it automatically; impact — Ask user for context |
| Command-specific scenarios | Each command has 1-3 additional scenarios (vague input, flat project, all files clean, etc.) |

All behaviors are clearly defined with specific actions (not vague "handle gracefully" statements). Example from discover degradation table:

```
| No source directories found (empty project) | Output: "No source directories found. Create your first module manually or run /opendesign:discover again after adding code." |
```

---

## Dimension F: Trellis Detection

**Result: PARTIAL (1 FAIL)**

### Detection Points per Bridge Spec

| Point | Bridge Spec Definition | Commands | Status |
|-------|----------------------|----------|--------|
| A | After `/opendesign:init` completes | init | **PASS** — Plugin init Step 2 + Step 7; Codex init Step 2 + Step 7 |
| B | Before development starts (context loading) | context | **PASS** — Plugin context Step 6; Codex context Step 6 |
| C | After requirements change | change | **PASS** — Plugin change Step 11; Fallback change Step 11; Codex change Step 11 |
| D | After impact analysis | impact | **PASS** — Plugin impact Step 9; Fallback impact Step 9; Codex impact Step 9 |
| — | (task PRD requires) | prd | **PASS** — Plugin prd Step 9; Fallback prd Step 9; Codex prd Step 9 |
| — | (task PRD requires) | discover | **PASS** — Plugin discover Step 8; Fallback discover Step 8; Codex discover Step 8 |
| — | (task PRD requires) | review | **FAIL** — No `test -d .trellis` in any review platform (plugin, fallback, Codex) |
| — | (explicitly excluded) | advise | **PASS** — No Trellis detection, as specified by task PRD |

### review Trellis Detection Gap

- **Evidence**: `.claude-plugin/skills/opendesign-review/SKILL.md` Step 5 (Output Next Steps) has no `test -d .trellis` block. Same for fallback (`.claude/skills/opendesign/review/SKILL.md`) and Codex (`.codex/agents/opendesign-review.toml`).
- **Expected**: After outputting the review report and next steps, the review command should append a Trellis task suggestion (similar to prd and discover).
- **Severity**: Minor — missing convenience, not a functional bug. The review command still produces its core output correctly.

---

## Dimension G: "下一步建议" (Chinese Next Steps)

**Result: PASS**

All 6 commands output Chinese next steps at the end of their report. Each set is actionable and specific:

| Command | Chinese Next Steps Content | Location |
|---------|--------------------------|----------|
| discover | 4 items: 检查 modules, 运行 prd, 检查依赖, 重新运行 discover | Plugin: lines 359-367 |
| prd | 3 items: 检查 prd.md, 运行 review, 运行 discover | Plugin: lines 288-295 |
| review | 4 items: 修复 Error, 处理 Warning, 重新运行 review, 运行 advise | Plugin: lines 244-251 |
| advise | 4 items: 检查评估, 运行 change, 变更记录内容说明, 调整后重新 advise | Plugin: lines 303-311 |
| change | 4 items: 运行 impact, 运行 review, 检查 REQ 文本, Trellis task 更新 | Plugin: lines 423-431 |
| impact | 5 items: 优先高风险, 创建 change, 运行 review, 创建 Trellis task, 通知负责人 | Plugin: lines 407-415 |

Trellis-aware commands (prd, discover, change, impact) also append a Chinese or bilingual Trellis task suggestion to their next steps.

---

## Dimension H: Sandbox Mode Audit (All Codex Agents)

**Result: PASS**

| Agent | Primary Action | Required Mode | Actual Mode | Correct |
|-------|---------------|---------------|-------------|---------|
| opendesign-init | Creates opendesign/ files | workspace-write | workspace-write | YES |
| opendesign-context | Reads context, writes post-dev updates | workspace-write | workspace-write | YES |
| opendesign-discover | Creates modules/*.md, updates index.yaml | workspace-write | workspace-write | YES |
| opendesign-prd | Writes/updates prd.md, updates index.yaml | workspace-write | workspace-write | YES |
| opendesign-review | Read-only document audit | workspace-read | workspace-read | YES |
| opendesign-advise | Read-only idea assessment | workspace-read | workspace-read | YES |
| opendesign-change | Creates change record, updates prd/modules/index | workspace-write | workspace-write | YES |
| opendesign-impact | Read-only dependency graph analysis | workspace-read | workspace-read | YES |

All 8 sandbox modes match the agent's primary behavior.

---

## Dimension I: modules/ <-> index.yaml Consistency

**Result: PASS**

### Module Template (from discover)

```markdown
# Module: <module-name>
## Description
## Requirements
## Dependencies
## Files
```

### index.yaml Module Schema (from discover)

```yaml
modules:
  - name: <module-name>
    description: <one-line summary>
    owners: []
    paths: [<source-root>/<module>/**]
    requirements: [REQ-NNN, REQ-NNN]
    depends_on: [<other-module>]
```

### Field Correspondence

| Module Template Field | index.yaml Field | Consistent? |
|----------------------|-----------------|-------------|
| Filename (base name) | `name` (kebab-case match) | YES |
| `## Description` | `description` | YES |
| `## Requirements` | `requirements` (REQ ID array) | YES |
| `## Dependencies` | `depends_on` (module name array) | YES |
| (not in template) | `owners` | N/A — index-specific metadata |
| `## Files` | `paths` (glob patterns) | YES — discover transform maps Files to paths |
| (not in template) | `paths` (additional globs beyond Files) | N/A — index can have more paths from code scan |

The discover workflow explicitly maps module template fields to index.yaml entries in Step 7. Both formats are documented in the same skill file, ensuring consistency.

---

## Dimension J: context/current.json Isolation

**Result: PASS**

### Mechanism Definition

The `must_read` / `may_need` / `do_not_read_by_default` mechanism is defined in:

1. **Init skill** (`.claude-plugin/skills/opendesign-init/SKILL.md` Step 6): Creates the initial `context/current.json` with all three arrays.
2. **Context skill** (`.claude-plugin/skills/opendesign-context/SKILL.md` Steps 3-4): Enforcement — AI reads only must_read, explains before touching may_need, never auto-loads do_not_read_by_default.
3. **Bridge spec** (`.trellis/spec/guides/opendesign-trellis-bridge.md` Section 2): Maps must_read to Trellis implement.jsonl.

### Enforcement Points

- **context skill Step 4**: "Only load files from must_read. Do NOT preload files from may_need or do_not_read_by_default."
- **context skill Cross-Module Discovery**: Pause-and-explain before loading may_need files; never auto-load do_not_read_by_default.
- **init skill Later Context Rules**: Rules 3-5 explicitly prohibit preloading may_need and do_not_read_by_default.
- **context skill Step 5**: Outputs "Available but not loaded (may_need)" in the context summary.

The mechanism is fully implemented and cross-referenced across init, context, and bridge specs.

---

## Dimension K: No-Trellis Path

**Result: PASS**

### Guard Pattern

All commands with Trellis detection use the same guard pattern:

```bash
test -d .trellis && echo "TRELLIS_EXISTS" || echo "NO_TRELLIS"
```

When `NO_TRELLIS`:
- The Trellis output block is skipped.
- No Trellis-related text appears in the command output.
- Core command behavior is identical (init creates files, context loads requirements, change creates records, etc.).

### Verified Commands

| Command | Has `test -d .trellis` Guard | Conditional Output | No-Trellis Path Clean |
|---------|---------------------------|-------------------|----------------------|
| init | YES (plugin + codex) | YES | YES |
| context | YES (plugin + codex) | YES | YES |
| discover | YES (all 3 platforms) | YES | YES |
| prd | YES (all 3 platforms) | YES | YES |
| change | YES (all 3 platforms) | YES | YES |
| impact | YES (all 3 platforms) | YES | YES |
| review | n/a (no detection) | n/a | YES (no Trellis output at all) |
| advise | n/a (excluded by design) | n/a | YES (no Trellis output at all) |

The bridge spec constraint is satisfied: "When .trellis/ is absent, all OpenDesign behaviors remain unchanged."

---

## Dimension L: Review/Advise Boundary

**Result: PASS**

### Responsibility Distinction

| Aspect | /opendesign:review | /opendesign:advise |
|--------|-------------------|-------------------|
| **Input** | Existing requirement documents (prd.md, modules/*.md, index.yaml) | User's proposed change idea + existing documents |
| **Analysis type** | Document quality audit | Idea feasibility assessment |
| **Output** | Structured issue report (Error/Warning/Info) with fix suggestions | Assessment report (Feasibility, Conflicts, Impact Scope, Approach, Alternatives, Risks) |
| **Modifies files?** | No (read-only) | No (read-only) |
| **Next step** | Fix issues, then run advise | Run change to create formal change record |

### Boundary Statement

Both the review and advise command stubs explicitly state the boundary:

- **review command stub** (line 37): "review vs advise boundary: review examines existing document quality; advise evaluates new idea feasibility. review = document audit, advise = idea assessment."
- **advise command stub** (line 39): "review vs advise boundary: review examines existing document quality; advise evaluates new idea feasibility. review = document audit, advise = idea assessment."
- **advise plugin skill** (line 39): "Distinguish between this command (advise) and `/opendesign:review` (review): review examines existing docs for quality; advise evaluates a new idea for feasibility."

No overlap or confusion. Both are read-only. Both delegate to change for actual modifications.

---

## Infrastructure Verification

### Init + Context Consistency

The init and context skills (pre-existing before v0.2) are consistent with v0.2 commands:

- **REQ ID format**: Both use `REQ-NNN` (three-digit zero-padded) — consistent.
- **File paths**: Both reference `opendesign/prd.md`, `opendesign/index.yaml`, `opendesign/context/current.json` — consistent.
- **Trellis detection**: init has Point A, context has Point B — consistent with bridge spec.
- **context/current.json schema**: init Step 6 creates it, context Step 3 reads it — field names match.
- **Module references**: init creates `modules: []` and `requirements: []` placeholders; v0.2 commands (discover, prd) populate them.
